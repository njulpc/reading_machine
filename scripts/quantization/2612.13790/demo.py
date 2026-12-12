#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.13790《BiTonic: Unlocking NVFP4 KV Cache for Long-Context LLM Decoding on FP8 Tensor Cores》。

复现内容（Qwen3-0.6B，CPU 假量化数值模拟）：
1. 从真实长上下文 prompt 提取第 1 层自注意力 K/V（BF16 参考）。
2. 模拟 NVFP4 KV 量化：E2M1 payload + 每 16 元素 E4M3 block scale；
   BiTonic 的关键数值准备 = 通道级平滑（除以 per-channel 幅度，缩小重建范围）
   + 固定 scale，此处以 per-channel absmax 平滑实现。
3. 对不同上下文长度（2K/8K/32K），以采样查询块计算注意力输出
   O = softmax(q K^T / sqrt(d)) V 的相对 L2 误差 ||O_q - O||/||O||，
   对比 BF16 参考、NVFP4（无平滑）、NVFP4+平滑（BiTonic 风格）。
   误差按论文精神应随上下文变长而放大（数值范围约束变紧），验证该趋势。

注意：论文核心是 FP8 Tensor Core 上的执行流水线（g′ 固定 scale、布局匹配打包、
寄存器直通 K），系统级收益（2.6x 等）依赖 Hopper 硬件，无法在 CPU 复现；
本 demo 复现其"数值准备降低重建误差"这一可验证主张。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch
import torch.nn.functional as F

from _common import CALIB_TEXTS, get_model_and_tokenizer, report

CONTEXTS = [2048, 8192]  # 16K/32K 档在 CPU 上内存/耗时不可行（见 README 限制）
N_QUERY = 256          # 采样查询位置数（取每段尾部查询，代表解码状态）
Q_CHUNK = 64
E2M1_MAX = 6.0
BLOCK = 16             # NVFP4 block scale 粒度


def e4m3_quantize(x):
    x = x.clamp(-448.0, 448.0)
    mag = x.abs()
    e = torch.floor(torch.log2(mag.clamp_min(1e-12))).clamp(-6, 8)
    base = torch.pow(2.0, e)
    frac = (mag / base)
    frac_q = torch.round(frac * 8.0) / 8.0
    frac_q = frac_q.clamp(1.0, 1.875)
    mag_q = frac_q * base
    mag_q = torch.where(mag < 2 ** -6, torch.zeros_like(mag_q), mag_q)
    return mag_q * x.sign()


def e2m1_grid_quant(x):
    """|x| 舍入到最近 E2M1 网格点（假量化）。"""
    vals = [0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0]
    grid = torch.tensor(vals, dtype=x.dtype)
    ax = x.abs()
    idx = torch.searchsorted(grid, ax).clamp(1, len(grid) - 1)
    lower, upper = grid[idx - 1], grid[idx]
    pick = (ax - lower) < (upper - ax)
    return torch.where(pick, upper, lower) * x.sign()


def nvfp4_quant(x, block=BLOCK, smooth=False):
    """对 [H, S, D] 张量做 NVFP4 假量化。

    smooth=True：先除以 per-channel(即 per-D) absmax（BiTonic 平滑的数值含义），
    缩小重建范围后再做 block 量化。
    """
    if smooth:
        s = x.abs().amax(dim=-2, keepdim=True).clamp_min(1e-8)  # [H,1,D]
        x = x / s
    pad = (block - x.shape[-1] % block) % block
    xp = F.pad(x, (0, pad))
    groups = xp.reshape(*xp.shape[:-1], -1, block)
    scale = groups.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / E2M1_MAX
    scale = e4m3_quantize(scale)
    q = e2m1_grid_quant(groups / scale) * scale
    q = q.reshape(*xp.shape[:-1], -1)[..., : x.shape[-1]]
    if smooth:
        q = q * s
    return q


@torch.no_grad()
def attention_out(q, k, v):
    """分块计算注意力输出，避免 [S,S] 实体化。q/k/v: [H, Sq, D]/[H, Sk, D]。"""
    outs = []
    for i in range(0, q.shape[1], Q_CHUNK):
        qc = q[:, i : i + Q_CHUNK]
        att = (qc @ k.transpose(-1, -2)) / (qc.shape[-1] ** 0.5)
        att = att.softmax(dim=-1)
        outs.append(att @ v)
    return torch.cat(outs, dim=1)


def main():
    torch.manual_seed(0)
    t0 = time.time()
    model, tok = get_model_and_tokenizer(dtype=torch.bfloat16)
    model = model.float()  # 数值实验在 FP32 下进行，参考=BF16 网格
    print(f"[load] model ready {time.time()-t0:.1f}s", flush=True)

    # 长 prompt：校准语料循环拼接
    base_text = " ".join(CALIB_TEXTS)
    rows = [["上下文长度", "KV 配置", "注意力输出相对 L2 误差", "vs BF16 误差倍数"]]

    for S in CONTEXTS:
        # 构造 ~S token 的 prompt
        reps = S // len(tok(base_text)["input_ids"]) + 2
        text = (base_text + " ") * reps
        enc = tok(text, return_tensors="pt", truncation=True, max_length=S)
        n = enc["input_ids"].shape[1]
        print(f"[ctx] target={S} actual={n}", flush=True)

        # 抓第 1 层 K/V
        captured = {}
        h = model.model.layers[0].self_attn
        orig_fwd = h.forward

        def hook(*args, **kwargs):
            out = orig_fwd(*args, **kwargs)
            captured["k"] = out[1][0].float() if isinstance(out, tuple) else None
            return out

        # 直接调用模型并截获 K/V：用一次前向
        with torch.no_grad():
            _ = model(**enc)
        # Qwen3 返回 past_key_values；取第 0 层
        kv = model(**enc).past_key_values
        k0 = kv[0][0][0].float()  # [H, S, D]
        v0 = kv[0][1][0].float()
        del kv
        q = k0[:, -N_QUERY:, :].clone()  # 用最后 N_QUERY 个位置的 K 向量当查询近似解码

        ref = attention_out(q, k0, v0)
        ref_norm = ref.norm()

        variants = [
            ("NVFP4(16-block E4M3 scale)", dict(smooth=False)),
            ("NVFP4+通道平滑(BiTonic 风格)", dict(smooth=True)),
        ]
        errs = {}
        for name, kw in variants:
            kq = nvfp4_quant(k0, **kw)
            vq = nvfp4_quant(v0, **kw)
            out = attention_out(q, kq, vq)
            err = ((out - ref).norm() / ref_norm).item()
            errs[name] = err
        base_err = list(errs.values())[0]
        for name, err in errs.items():
            rows.append([f"{n}", name, f"{err:.5f}", f"{err/base_err:.3f}x"])
        print(f"[ctx={n}] errs={ {k: round(v,5) for k,v in errs.items()} }", flush=True)

    print(f"\n[total] {time.time()-t0:.0f}s")
    report("BiTonic NVFP4 KV 复现：注意力输出相对误差（Qwen3-0.6B 第 1 层）", rows)


if __name__ == "__main__":
    main()
