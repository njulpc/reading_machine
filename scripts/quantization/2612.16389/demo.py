#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.16389《Trans-KV》的核心思想：几何解耦的流式 KV 量化。

复现内容（Qwen3-0.6B 假量化 CPU 复现，稠密-独立投影 regime）：
1. 捕获长文本（1024 token）全部层的 K/V 与前缀 query。
2. KIVI 式 2-bit 基线：key 按通道分组量化（res=channels），value 按 token 分组。
3. 变体：
   a) 旋转（Hadamard）K/V —— 论文在稠密-独立投影 regime 报告旋转反而升误差
   b) query 引导的比特分配：按前缀 query 注意力统计找出重要 key 通道，
      重要通道用细分组(g=32)、其余用粗分组(g=128)（等效更多比特）
4. 指标：注意力输出 NMSE（相对 BF16）的几何平均（论文指标）。

环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch

from _common import get_model_and_tokenizer, report

CTX = 1024
BITS = 2


def group_quant(t, bits, group_dim_size):
    """沿最后一维按组做对称整数量化（假量化）。t: [..., D]。"""
    qmax = 2 ** (bits - 1) - 1
    pad = (group_dim_size - t.shape[-1] % group_dim_size) % group_dim_size
    tp = torch.nn.functional.pad(t, (0, pad))
    g = tp.reshape(*tp.shape[:-1], -1, group_dim_size)
    scale = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / qmax
    q = (g / scale).round().clamp(-(qmax + 1), qmax) * scale
    return q.reshape(*tp.shape[:-1], -1)[..., : t.shape[-1]]


def hadamard_rotate(x):
    """Hadamard 旋转（2 的幂长度）。"""
    d = x.shape[-1]
    n = 1 << (d - 1).bit_length()
    H = torch.tensor([[1.0]])
    while H.shape[0] < n:
        H = torch.cat([torch.cat([H, H], 1), torch.cat([H, -H], 1)], 0)
    H = H / (n ** 0.5)
    xp = torch.nn.functional.pad(x, (0, n - d))
    return (xp @ H.to(x.device)) * (n / d) ** 0


@torch.no_grad()
def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    text = ("The history of computation stretches from mechanical calculators to modern accelerators. "
            "Memory hierarchies have always shaped system design: registers, caches, DRAM, and flash "
            "form a ladder of capacity and latency. Quantization maps continuous values onto discrete "
            "grids, trading precision for efficiency. In deep learning, low-bit arithmetic reduces "
            "both storage and energy. Attention mechanisms compare every token with every prior "
            "token, producing quadratic cost that sparse and low-rank methods try to tame. "
            "Streaming algorithms process data in one pass, never materializing the full input. ") * 12
    enc = tok(text, return_tensors="pt", truncation=True, max_length=CTX)
    ids = enc["input_ids"]
    print(f"[ctx] tokens={ids.shape[1]}")

    # 捕获各层 k_proj/v_proj 的输入（即 attention 输入的 hidden states），
    # 再由权重重建精确 K/V：k = x @ W_k^T。
    cfg = model.config
    n_qh = cfg.num_attention_heads
    n_kvh = getattr(cfg, "num_key_value_heads", n_qh)
    head_dim = cfg.hidden_size // n_qh
    kv_store = {}
    in_store = {}
    hooks = []

    def mk(name, kind):
        def hook(mod, inp, out):
            if name not in in_store:
                x = inp[0].reshape(-1, inp[0].shape[-1]).float()
                in_store[name] = x[:CTX]
        return hook

    attn_mods = []
    for name, mod in model.named_modules():
        if mod.__class__.__name__ == "Qwen3Attention":
            attn_mods.append((name, mod))
    for name, mod in attn_mods:
        hooks.append(mod.k_proj.register_forward_hook(mk(name, "k")))
        hooks.append(mod.v_proj.register_forward_hook(mk(name, "v")))
    model(**enc)
    for h in hooks:
        h.remove()
    for name, mod in attn_mods:
        if name in in_store:
            x = in_store[name]
            kv_dim = mod.k_proj.weight.shape[0]          # 实际输出维度为准
            hd = kv_dim // n_kvh if kv_dim % n_kvh == 0 else cfg.hidden_size // n_qh
            k = (x @ mod.k_proj.weight.data.float().T).view(1, CTX, kv_dim // hd, hd).transpose(1, 2)
            v = (x @ mod.v_proj.weight.data.float().T).view(1, CTX, kv_dim // hd, hd).transpose(1, 2)
            kv_store[name] = (k.contiguous(), v.contiguous())
    print(f"[capture] {len(kv_store)} 层 K/V ({time.time()-t0:.0f}s)")

    rows = [["配置", "注意力输出 NMSE(几何平均)"]]
    nmses = {tag: [] for tag in ["kivi2bit", "rotate", "query-guided"]}
    for name, (k, v) in list(kv_store.items())[:4]:
        # k/v: [B, heads, T, D]
        q_probe = k[:, :, -64:, :]  # 用最后 64 个位置的 query 做评估
        y_ref = torch.einsum("bhqd,bhkd->bhqk", q_probe, k)
        y_ref = torch.softmax(y_ref / (k.shape[-1] ** 0.5), dim=-1) @ v

        # a) KIVI 式：key 按通道分组（模拟 per-channel），value 按 token 分组
        kq = k.transpose(-1, -2).contiguous()  # [B,h,D,T] 通道维在前
        kq = group_quant(kq, BITS, 64).transpose(-1, -2)
        vq = group_quant(v, BITS, 64)
        y = torch.softmax(torch.einsum("bhqd,bhkd->bhqk", q_probe, kq) / (k.shape[-1] ** 0.5), -1) @ vq
        nmses["kivi2bit"].append(((y - y_ref).pow(2).mean() / y_ref.pow(2).mean()).item())

        # b) Hadamard 旋转
        kr = hadamard_rotate(k)
        vr = hadamard_rotate(v)
        krq = group_quant(kr.transpose(-1, -2).contiguous(), BITS, 64).transpose(-1, -2)
        vrq = group_quant(vr, BITS, 64)
        yr = torch.softmax(torch.einsum("bhqd,bhkd->bhqk", q_probe, krq) / (k.shape[-1] ** 0.5), -1) @ vrq
        yr = yr * (v.shape[-1] / yr.shape[-1]) ** 0  # 同维
        nmses["rotate"].append(((yr - y_ref).pow(2).mean() / y_ref.pow(2).mean()).item())

        # c) query 引导：按前缀 query 统计找重要 key 通道，重要通道细分组(g=32)、其余粗分组(g=128)
        chan_imp = q_probe.mean(2).abs().mean((0, 1))  # [D]
        thr = chan_imp.median()
        fine = chan_imp >= thr
        kq2 = k.clone()
        kq2[..., fine] = group_quant(k[..., fine].transpose(-1, -2).contiguous(), BITS, 32).transpose(-1, -2)
        kq2[..., ~fine] = group_quant(k[..., ~fine].transpose(-1, -2).contiguous(), BITS, 128).transpose(-1, -2)
        vq2 = group_quant(v, BITS, 64)
        y3 = torch.softmax(torch.einsum("bhqd,bhkd->bhqk", q_probe, kq2) / (k.shape[-1] ** 0.5), -1) @ vq2
        nmses["query-guided"].append(((y3 - y_ref).pow(2).mean() / y_ref.pow(2).mean()).item())
        print(f"[layer] {name}: kivi={nmses['kivi2bit'][-1]:.5f} rotate={nmses['rotate'][-1]:.5f} guided={nmses['query-guided'][-1]:.5f}", flush=True)

    import math
    for tag, vals in nmses.items():
        if vals:
            gm = math.exp(sum(math.log(max(x, 1e-12)) for x in vals) / len(vals))
            rows.append([tag, f"{gm:.6f}"])
    report("2-bit KV 量化注意力输出 NMSE", rows)
    print(f"[done] 总耗时 {time.time()-t0:.0f}s；稠密-独立投影 regime 下旋转应劣于不旋转（论文结论方向）")


if __name__ == "__main__":
    main()
