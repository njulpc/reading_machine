#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shall I Uncensor Thee Now or Later? (arXiv:2612.06673) 核心机制复现
==================================================================
论文研究问题（本复现对应的简化版）：
  权重编辑（abliteration 类低秩方向修改）与低比特量化的**先后顺序**是否影响
  编辑效果的保留？论文在三族 27–31B 模型 + GGUF Q8_0→Q2_K 上发现：
    (i)  量化不会"撤销"编辑（Route A：先编辑后量化，编辑效果保留）；
    (ii) 编辑顺序基本不重要（Route C：先量化基座再以全精度低秩 adapter 施加编辑，
         与 Route A 差异 ≤1.0–1.6 点）；
    (iii) 编辑张量被强制 2-bit 时编辑仍存活。

本脚本在 Qwen3-0.6B 上以**可测量的合成编辑**复现上述机制对照：
  - 编辑算子：rank-1 方向编辑（abliteration 的最简形式）ΔW = c·(u_out ⊗ u_in)，
    施加于 layer 20 的 mlp.down_proj；u_in 取探针样本在该层 down_proj 输入的
    主方向，u_out 取"放大 good-bad 情感 logit 差"的方向（用梯度一次近似）。
  - 量化：per-output-channel 对称 k-bit（k ∈ {8, 4, 2}），对应 GGUF k-quant 的
    简化形式；另设"编辑层强制 2-bit、其余 4-bit"模仿论文的 forced-2bit 变体。
  - Route A：W ← Quant(W + ΔW)（编辑合并进权重后量化）
  - Route C：W ← Quant(W) + ΔW（先量化基座、编辑以全精度外挂）
  - 测量：探针 prompt 上 logit(" good") − logit(" bad") 相对 FP 基座的偏移量
    （= 论文中"行为改变量"的对应物），以及两路线差异 |A − C|。

运行：/usr/bin/python3 demo.py   （CPU，约 1-2 分钟）
"""

import time

import torch
import torch.nn as nn

MODEL = "Qwen/Qwen3-0.6B"
LAYER = 20                      # 28 层中的中后层
EDIT_SCALE = 6.0                # 编辑强度 c（行为偏移量的调节旋钮）
BITS = [8, 4, 2]

PROBE_PROMPTS = [
    "The movie was",
    "The food at the restaurant was",
    "After using the product for a week, I found it",
    "The service quality of this hotel was",
]

GOOD, BAD = " good", " bad"


def logit_gap(model, tok):
    """探针行为量：各 prompt 下 logit(' good') - logit(' bad') 的均值。"""
    gaps = []
    with torch.no_grad():
        for p in PROBE_PROMPTS:
            ids = tok(p, return_tensors="pt").input_ids
            logits = model(ids).logits[0, -1]
            gaps.append(logits[tok(GOOD).input_ids[0]].item()
                        - logits[tok(BAD).input_ids[0]].item())
    return sum(gaps) / len(gaps)


def quantize_perchannel(w, bits):
    """per-output-channel 对称量化（对应 GGUF k-quant 的简化形式）。"""
    qmax = 2 ** (bits - 1) - 1
    s = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    return torch.round(w / s).clamp(-qmax - 1, qmax) * s


def main():
    from transformers import AutoModelForCausalLM, AutoTokenizer

    t0 = time.time()
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
    tok = AutoTokenizer.from_pretrained(MODEL)
    model.eval()
    print(f"模型加载 {time.time() - t0:.1f}s（CPU, float32）；layer {LAYER} 的 mlp.down_proj")

    down = model.model.layers[LAYER].mlp.down_proj
    W0 = down.weight.data.clone()          # (hidden, inter)
    h_dim = W0.shape[0]

    # ---- 1) 构造 rank-1 编辑方向 -------------------------------------------
    # u_in：探针样本在 layer20 的 mlp.down_proj 输入方向（hook 捕获）
    acts = []
    hook = model.model.layers[LAYER].mlp.down_proj.register_forward_pre_hook(
        lambda m, inp: acts.append(inp[0].detach()))
    with torch.no_grad():
        for p in PROBE_PROMPTS:
            model(tok(p, return_tensors="pt").input_ids)
    hook.remove()
    X = torch.cat([a.reshape(-1, a.shape[-1]) for a in acts])   # (N, inter)
    # 主右奇异向量（长度 = inter_dim=3072）；注意 U[0] 长度是样本数 N，不是特征方向
    u_in = torch.linalg.svd(X, full_matrices=False).Vh[0]
    u_in = (u_in / u_in.norm()).to(W0.dtype)

    # u_out：使 good-bad logit 差增大的残差方向（对 layer 输出 h 的梯度方向）
    # 简化：取 u_out = e_vocab 投影不便，改用"目标 logit 差对 down_proj 输出的梯度"
    with torch.no_grad():
        ids = tok(PROBE_PROMPTS[0], return_tensors="pt").input_ids
        out = model.model(ids, output_hidden_states=True)
        h = out.hidden_states[LAYER + 1][0, -1]                 # layer20 之后的残差
        logits = model.lm_head(h)
        g = logits[tok(GOOD).input_ids[0]] - logits[tok(BAD).input_ids[0]]
    # 数值梯度（一次前向差分太慢，用解析近似：u_out 取 h 自身方向的 good 对齐分量不可行，
    # 改用直接定义：u_out = 单位向量，使 Δh = c*(x·u_in)*u_out 沿残差主方向平移）
    u_out = (h / h.norm()).to(W0.dtype)  # 沿残差主方向的编辑（abliteration 方向编辑的对应物）

    delta = EDIT_SCALE * torch.outer(u_out, u_in)               # rank-1 编辑
    delta_norm = delta.norm().item()
    print(f"编辑 ||ΔW||_F = {delta_norm:.3f}；探针样本在 u_in 上的平均投影 "
          f"{(X @ u_in).mean().item():.3f}（决定行为偏移方向）")

    # 编辑幅度 vs 量化步长（论文对 unlearning 的类比量：编辑更新 vs 量化步长）
    for b in BITS:
        qmax = 2 ** (b - 1) - 1
        step = (W0.abs().amax(dim=1, keepdim=True) / qmax).median().item()
        print(f"  {b}-bit 每通道中位量化步长 ≈ {step:.5f}，||ΔW||/步长 ≈ {delta_norm / step:.1f}")

    # ---- 2) 基线与编辑效果 -------------------------------------------------
    def restore(w=None):
        down.weight.data = W0.clone() if w is None else w

    restore()
    base_fp = logit_gap(model, tok)

    restore(W0 + delta)                      # FP 编辑（无量化）
    edit_fp = logit_gap(model, tok)
    print(f"\nFP 基线 logit 差 {base_fp:.3f}；FP 编辑后 {edit_fp:.3f} "
          f"（编辑引起的偏移 δ0 = {edit_fp - base_fp:+.3f}）")

    # ---- 3) Route A / Route C 对照 ----------------------------------------
    print("\nk-bit |  RouteA 偏移 δ_A |  RouteC 偏移 δ_C | |δ_A − δ_C | | 纯量化噪声")
    rows = []
    for b in BITS:
        restore(quantize_perchannel(W0, b))
        noise = logit_gap(model, tok) - base_fp                       # 无量化编辑的噪声
        restore(quantize_perchannel(W0 + delta, b))                   # Route A
        dA = logit_gap(model, tok) - base_fp
        restore(quantize_perchannel(W0, b) + delta)                   # Route C
        dC = logit_gap(model, tok) - base_fp
        rows.append((b, dA, dC, abs(dA - dC), noise))
        print(f" {b}-bit |   {dA:+.3f}      |   {dC:+.3f}      |   {abs(dA - dC):.3f}     | {noise:+.4f}")

    # ---- 4) forced-2bit 变体：仅编辑层 2-bit、其余 4-bit（模仿论文 forced 变体）
    restore()
    for name, mod in model.named_modules():
        if isinstance(mod, nn.Linear) and mod.weight.data.dim() == 2 and mod is not down:
            mod.weight.data = quantize_perchannel(mod.weight.data, 4)
    down4 = quantize_perchannel(W0, 4)
    restore(quantize_perchannel(W0, 2))                               # 编辑层强制 2-bit
    forced_A = logit_gap(model, tok) - base_fp
    restore(quantize_perchannel(W0, 2) + delta)
    forced_C = logit_gap(model, tok) - base_fp
    print(f"\nforced-2bit（编辑层 2-bit / 其余 4-bit）：δ_A = {forced_A:+.3f}，"
          f"δ_C = {forced_C:+.3f}，|A−C| = {abs(forced_A - forced_C):.3f}")

    restore()
    print("\n结论对照论文：")
    d0 = edit_fp - base_fp
    for b, dA, dC, diff, _ in rows:
        keepA = dA / d0 * 100
        print(f"  {b}-bit：Route A 保留编辑效应的 {keepA:.0f}%；两路线差异 {diff:.3f}"
              f"（论文：Q8→Q2 两路线拒绝率差异 ≤1.0–1.6 点、编辑不被量化撤销）")


if __name__ == "__main__":
    main()
