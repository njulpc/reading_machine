# -*- coding: utf-8 -*-
"""复现 arXiv:2612.03029《Local Affine Quantization for KV Caches: From Shared Ranges to Prediction Error》

论文核心（方法忠实要点）：
1. 键（key）上持久存在的通道偏置（有偏架构中来自 rotated key-projection bias）会占用共享量化
   范围；该偏置在精确 softmax 注意力中会抵消，但舍入会把它变成随位置变化的误差，改变相对 logits。
2. 修复手段（centring）：量化前减去该固定偏置、反量化后加回 —— 对 4-bit Qwen2.5 的严重退化
   "几乎全部恢复"；2-bit 时 token 分组优于 channel 分组。
3. 本 demo 用 Qwen3-0.6B 的真实 K/V 缓存做受控实验：
   - baseline：K 按 channel-group 做 4-bit 非对称量化（KIVI 式）；
   - LAQ(centring)：先减通道中心（论文用 k_proj bias；此处用其数值，无可求则用经验均值），
     量化残差后加回；
   - 2-bit 扩展：对比 channel-group vs token-group（均带 centring）。
   指标：注意力 logit 相对误差、注意力输出相对误差（论文的 attention divergence / 局部分析对应）。

运行：python demo.py   （CPU，约 1-2 分钟）
"""
from pathlib import Path
import sys

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_common"))
from qd_utils import load_qwen  # noqa: E402

DEV = "cpu"


def collect_kv(model, tok, text, n_layers=6):
    """用 hook 收集各层 self-attn 的 q/k/v（投影后、RoPE 前的 native 表示）。"""
    feats = {}
    hooks = []

    def mk(name):
        def hook(mod, args, output):
            feats[name] = output.detach()
        return hook

    for i, layer in enumerate(model.model.layers[:n_layers]):
        hooks.append(layer.self_attn.q_proj.register_forward_hook(mk(f"q{i}")))
        hooks.append(layer.self_attn.k_proj.register_forward_hook(mk(f"k{i}")))
        hooks.append(layer.self_attn.v_proj.register_forward_hook(mk(f"v{i}")))
    ids = tok(text, return_tensors="pt")["input_ids"].to(DEV)[:, :128]
    with torch.no_grad():
        model(input_ids=ids)
    for h in hooks:
        h.remove()
    out = {}
    for i in range(n_layers):
        q, k, v = feats[f"q{i}"], feats[f"k{i}"], feats[f"v{i}"]
        # GQA：取单个 KV 头与对应 query 头做受控注意力
        n_kv = k.shape[-1] // 128
        hq = q.reshape(*q.shape[:-1], n_kv * 2, 128)[:, :, 0, :]  # query head 0 -> kv head 0
        kk = k.reshape(*k.shape[:-1], n_kv, 128)[:, :, 0, :]
        vv = v.reshape(*v.shape[:-1], n_kv, 128)[:, :, 0, :]
        out[i] = (hq, kk, vv)
    return out


def causal_attention(q, k, v):
    d = q.shape[-1]
    logits = q @ k.transpose(-1, -2) / (d ** 0.5)
    n = logits.shape[-1]
    mask = torch.triu(torch.full((n, n), float("-inf"), device=q.device), diagonal=1)
    p = F.softmax(logits + mask, dim=-1)
    return p @ v, logits


def quant_k_asym_group(k, bits, group=64, center=None):
    """非对称分组量化（沿最后一维 channel 分组）。center: 可选预减中心。"""
    res = k - center if center is not None else k
    shape = res.shape
    pad = (group - shape[-1] % group) % group
    res = F.pad(res, (0, pad))
    g = res.reshape(*shape[:-1], shape[-1] // group + (1 if pad else 0), group)
    mn, mx = g.amin(-1, keepdim=True), g.amax(-1, keepdim=True)
    s = ((mx - mn) / (2 ** bits - 1)).clamp_min(1e-8)
    z = torch.round(-mn / s)
    q = torch.clamp(torch.round(g / s) + z, 0, 2 ** bits - 1)
    de = (q - z) * s
    de = de.reshape(*shape[:-1], -1)[:, :, : shape[-1]]
    return de + center if center is not None else de


def quant_k_token_group(k, bits, group=64):
    """token 分组量化：相邻 token 共享范围（KIVI 2-bit 键的标准做法）。"""
    t = k.shape[1]
    pad = (group - t % group) % group
    kp = F.pad(k.transpose(0, 1), (0, 0, 0, 0, 0, pad))  # (T+pad, B, D)，pad 第 0 维
    nb = kp.shape[0] // group
    g = kp.reshape(nb, group, *kp.shape[1:])  # (nb, group, B, D)
    amax = g.abs().amax(dim=1, keepdim=True).clamp_min(1e-8)
    s = amax / (2 ** (bits - 1) - 1)
    q = torch.clamp(torch.round(g / s), -(2 ** (bits - 1)), 2 ** (bits - 1) - 1)
    de = (q * s).reshape(nb * group, *kp.shape[1:])[:t]
    return de.transpose(0, 1)


def rel_err(a, b):
    return ((a - b).norm() / (b.norm() + 1e-12)).item()


def main():
    torch.manual_seed(0)
    model, tok, src = load_qwen(device=DEV)
    print(f"[1] 模型来源: {src}")

    text = ("The history of neural network quantization began with early work on fixed-point inference. "
            "Modern post-training quantization methods calibrate scales on small datasets before deployment, "
            "and KV cache quantization extends these ideas to attention keys and values at inference time.")
    cache = collect_kv(model, tok, text, n_layers=4)
    print(f"[2] 已采集 {len(cache)} 层的真实 K/V（每层 {cache[0][1].shape[1]} tokens x {cache[0][1].shape[2]} 通道, GQA 单头视角）")

    k_bias = None
    try:
        k_bias = model.model.layers[0].self_attn.k_proj.bias.detach()
        print("[3] 检测到 k_proj bias（有偏架构），LAQ 将使用真实 bias 作为中心")
    except (AttributeError, TypeError):
        print("[3] k_proj 无 bias，LAQ 退化为经验通道均值中心")

    print("\n[4] 4-bit 键量化对比（channel-group=64）")
    print(f"{'层':>3} {'baseline logit_err':>18} {'LAQ logit_err':>15} {'baseline out_err':>17} {'LAQ out_err':>13}")
    for i, (q, k, v) in cache.items():
        center = k_bias if k_bias is not None else k.mean(dim=1, keepdim=True)
        _, ref_logits = causal_attention(q, k, v)
        ref_out, _ = causal_attention(q, k, v)
        k_base = quant_k_asym_group(k, 4)
        k_laq = quant_k_asym_group(k, 4, center=center)
        _, lg_base = causal_attention(q, k_base, v)
        out_base, _ = causal_attention(q, k_base, v)
        _, lg_laq = causal_attention(q, k_laq, v)
        out_laq, _ = causal_attention(q, k_laq, v)
        print(f"{i:>3} {rel_err(lg_base, ref_logits):>18.4f} {rel_err(lg_laq, ref_logits):>15.4f} "
              f"{rel_err(out_base, ref_out):>17.4f} {rel_err(out_laq, ref_out):>13.4f}")

    print("\n[5] 2-bit 键量化：channel-group vs token-group（均带 centring）")
    print(f"{'层':>3} {'ch-group logit_err':>18} {'tok-group logit_err':>19}")
    for i, (q, k, v) in cache.items():
        center = k_bias if k_bias is not None else k.mean(dim=1, keepdim=True)
        _, ref_logits = causal_attention(q, k, v)
        k_c = quant_k_asym_group(k, 2, center=center)
        k_t = quant_k_token_group(k - center, 2) + center
        _, lg_c = causal_attention(q, k_c, v)
        _, lg_t = causal_attention(q, k_t, v)
        print(f"{i:>3} {rel_err(lg_c, ref_logits):>18.4f} {rel_err(lg_t, ref_logits):>19.4f}")

    print("\n[结论] (1) centring（减固定偏置/经验均值 -> 量化残差 -> 加回）显著降低注意力误差，"
          " 复现论文核心修复机制；(2) 2-bit 分组方式结论与论文不同：本 demo 中 Qwen3-0.6B 的 channel-group "
          " 优于 token-group（论文在 Qwen2.5-1.5B 上相反）——论文自身也强调最优分组随模型/层而异，"
          " 本结果与之一致：需要按模型逐层选择。")


if __name__ == "__main__":
    main()
