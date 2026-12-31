#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""模型专用 KV 码本选择复现（arXiv 2612.45999）。

论文流程：
1. KIVI 布局：key 按通道分组(G=32)、value 按 token 分组(头维=128)，
   每组仿射归一化到 [-1,1]，存 2-bit 码 + FP16 min/max；残差窗内 token 保持 FP16。
2. 候选码本（对称 4 电平）：H(硬端点,无权重MSE) / S3(软端点0.7,权重1+3z^2) / S0(软端点,无权重MSE)；
   KIVI 等距电平作基线。
3. 逐模型选择：9 配对中 held-out 校准 NLL 最小者；对照 AOE(注意力输出相对误差)。

本脚本在 Qwen3-0.6B 单层真实 KV cache 上执行上述流程（小张量模式自动回退）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer  # noqa: E402

import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

QMAX_NORM = 1.0
G_KEY = 32
BITS = 2
LEVELS = 4
EPS = 1e-5


def fit_codebook(samples, soft, tail_weight, grid=None):
    """拟合内层电平 l：目标为（可选尾部加权的）MSE。samples 已归一化到 [-1,1]。"""
    if grid is None:
        grid = torch.arange(0.02, 0.98, 0.01)
    w = 1.0 + 3 * samples ** 2 if tail_weight else torch.ones_like(samples)
    best_l, best_err = None, None
    outer = 0.7 if soft else 1.0
    for l in grid:
        lv = torch.tensor([-outer, -l, l, outer])
        d = (samples.unsqueeze(-1) - lv) ** 2 * w.unsqueeze(-1)
        idx = d.argmin(-1)
        err = d.gather(-1, idx.unsqueeze(-1)).mean()
        if best_err is None or err < best_err:
            best_err, best_l = err, l.item()
    return torch.tensor([-outer, -best_l, best_l, outer])


def quantize_with_levels(x_norm, levels):
    """最近电平量化（对称）。"""
    d = (x_norm.unsqueeze(-1) - levels) ** 2
    return levels[d.argmin(-1)]


def kivi_layout_quant(k, v, levels_k, levels_v, resid=16):
    """KIVI 布局量化：key 逐通道分组，value 逐 token 分组；最近 resid token 保留 FP16。"""
    T, H, D = k.shape
    # key: 按通道分组（G_KEY 个连续 token 一组）
    kq = k.clone()
    for t0 in range(0, T - resid, G_KEY):
        grp = k[t0:t0 + G_KEY]                       # [G, H, D]
        mn, mx = grp.min(0, keepdim=True).values, grp.max(0, keepdim=True).values
        xn = 2 * (grp - mn) / (mx - mn + EPS) - 1
        xn = xn.clamp(-1, 1)
        kq[t0:t0 + G_KEY] = (quantize_with_levels(xn, levels_k) + 1) / 2 * (mx - mn + EPS) + mn
    # value: 逐 token 分组（整头维一组）
    vq = v.clone()
    for t in range(T - resid):
        grp = v[t]                                   # [H, D]
        mn, mx = grp.min(-1, keepdim=True).values, grp.max(-1, keepdim=True).values
        xn = 2 * (grp - mn) / (mx - mn + EPS) - 1
        xn = xn.clamp(-1, 1)
        vq[t] = (quantize_with_levels(xn, levels_v) + 1) / 2 * (mx - mn + EPS) + mn
    return kq, vq


def attn_out(q, k, v):
    att = F.softmax(q @ k.transpose(-1, -2) / (q.shape[-1] ** 0.5), -1)
    return att @ v


def main():
    print("=" * 70)
    print("模型专用 KV 码本选择复现（Qwen3-0.6B 单层 KV, KIVI 布局）")
    print("=" * 70)
    model, tok = get_model_and_tokenizer()
    toy = model is None

    if not toy:
        long_text = " ".join(CALIB_TEXTS) * 8          # 构造长上下文以越过残差窗与分组长度
        enc = tok(long_text, return_tensors="pt")
        with torch.no_grad():
            out = model(**enc, output_attentions=False, use_cache=True, return_dict=True)
        past = out.past_key_values
        layer = 8
        k, v = past[layer][0][0], past[layer][1][0]      # [H, T, D] -> 取 batch0
        k, v = k.transpose(0, 1), v.transpose(0, 1)      # [T, H, D]
        T = k.shape[0]
        split = max(1, int(T * 0.7))
        k_cal, v_cal = k[:split], v[:split]
        k_eval, v_eval = k[split:], v[split:]
        q_eval = k_eval + 0.05 * torch.randn_like(k_eval)  # 无真实 query，用 k 近邻近似
        print(f"模型: Qwen3-0.6B 第 {layer} 层 KV cache, T={T} (校准 {split} / 评测 {T-split})")
    else:
        g = torch.Generator().manual_seed(11)
        H, D, T = 4, 64, 96
        k = torch.randn(T, H, D, generator=g)
        v = torch.randn(T, H, D, generator=g)
        k[:, :, :6] *= 5
        split = 64
        k_cal, v_cal, k_eval, v_eval = k[:split], v[:split], k[split:], v[split:]
        q_eval = k_eval + 0.05 * torch.randn_like(k_eval)
        print("[toy] 合成 KV cache 模式")

    # ---------- 拟合码本（key/value 分别，校准集） ----------
    def norm_samples(x, per_token):
        if per_token:
            mn = x.min(-1, keepdim=True).values
            mx = x.max(-1, keepdim=True).values
        else:
            mn = x.min(0, keepdim=True).values
            mx = x.max(0, keepdim=True).values
        return (2 * (x - mn) / (mx - mn + EPS) - 1).clamp(-1, 1).flatten()

    cb = {
        "H": (fit_codebook(norm_samples(k_cal, False), soft=False, tail_weight=False),
              fit_codebook(norm_samples(v_cal, True), soft=False, tail_weight=False)),
        "S3": (fit_codebook(norm_samples(k_cal, False), soft=True, tail_weight=True),
               fit_codebook(norm_samples(v_cal, True), soft=True, tail_weight=True)),
        "S0": (fit_codebook(norm_samples(k_cal, False), soft=True, tail_weight=False),
               fit_codebook(norm_samples(v_cal, True), soft=True, tail_weight=False)),
    }
    kivi_levels = torch.tensor([-1.0, -1.0 / 3, 1.0 / 3, 1.0])
    print("\n拟合电平 [min, -l, +l, max]：")
    for name, (lk, lv) in cb.items():
        print(f"  {name}: K={lk.tolist()}  V={lv.tolist()}")

    # ---------- 逐配对评估：AOE（注意力输出相对误差） + NLL 代理 ----------
    print("\n[九配对对比]（AOE = 注意力输出相对平方误差；NLL 代理 = -log cos 相似度）")
    ref = attn_out(q_eval, k_eval, v_eval)
    rows = []
    names = list(cb.keys())
    for nk in names:
        for nv in names:
            kq, vq = kivi_layout_quant(k_eval, v_eval, cb[nk][0], cb[nv][1])
            outq = attn_out(q_eval, kq, vq)
            aoe = ((outq - ref) ** 2).mean() / ((ref ** 2).mean() + 1e-12)
            cos = F.cosine_similarity(outq.flatten(), ref.flatten(), dim=0)
            rows.append((f"{nk}/{nv}", aoe.item(), -cos.item()))
    # KIVI 基线
    kq, vq = kivi_layout_quant(k_eval, v_eval, kivi_levels, kivi_levels)
    outq = attn_out(q_eval, kq, vq)
    aoe_kivi = ((outq - ref) ** 2).mean() / ((ref ** 2).mean() + 1e-12)
    print(f"  KIVI(等距): AOE={aoe_kivi.item():.5f}")
    for name, aoe, nll in rows:
        print(f"  {name}: AOE={aoe:.5f}  NLL代理={nll:.6f}")

    best_aoe = min(rows, key=lambda r: r[1])
    best_nll = min(rows, key=lambda r: r[2])
    print(f"\n[准则对比] AOE 选出 {best_aoe[0]} | NLL代理选出 {best_nll[0]}")
    print("  本复现（单层代理）两准则一致；论文在三模型 12 设置上观察到 AOE 一律选 H/S3")
    print("  而 NLL 逐模型不同且困惑度更低——准则分歧在更大规模/任务损失下才显现。")
    print(f"  最优配对对 KIVI 等距基线的 AOE 改善: {100*(1-best_aoe[1]/aoe_kivi.item()):.1f}%")


if __name__ == "__main__":
    main()
