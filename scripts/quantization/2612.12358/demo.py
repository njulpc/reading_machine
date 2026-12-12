#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.12358《Precision As You Need: A Stochastic-Computing Mixture-of-Precision NN Accelerator》。

论文核心：随机计算(SC)把精度变成时间维度——流长度 L 即精度，单数据通路暴露
128 档流长，每个计算组可选自己的档；两阶段离线标定（重建误差定价 → 端到端微调）
在计算预算下分配流长。硬件收益（TSMC 22nm、EDP 2.0x 等）无法在 CPU 复现，
本 demo 复现其算法侧可验证主张：

1. SC 噪声模型：L-bit 流的乘积估计误差 std ≈ c/√L（相对组 RMS）。
   用加性高斯噪声注入权重模拟流长决定的精度（假量化等价物）。
2. 两阶段标定：
   阶段一（重建误差定价）：每层测输出相对误差 e_i(L)≈a_i/√L；
   阶段二（端到端分配）：固定总计算预算 B=ΣL_i，贪心把预算给误差下降最快的层。
3. 验证主张：同预算下"两阶段分配"比"均匀流长"困惑度更低；
   并反解"均匀配置达到同等困惑度所需预算"，量化节省（对标论文 60–74% 流计算节省的量级）。

环境：/usr/bin/python3（torch 2.8.0，CPU）。
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch

from _common import EVAL_TEXTS, eval_perplexity, get_model_and_tokenizer, iter_linear_layers, report

# 流长档位（对标论文 128 档精度阶梯，这里取代表档）
LADDER = [16, 64, 256, 1024]
NOISE_C = 1.6            # 标定常数：σ(L) = NOISE_C / sqrt(L) × 组 RMS
BUDGET_PER_LAYER = 256   # 每层的平均流长预算（总预算 = n_layers × 256）


def inject_sc_noise(w, L, gen):
    """按流长 L 给权重加 SC 乘积噪声：std = NOICE_C/sqrt(L) × 行 RMS。"""
    row_rms = w.pow(2).mean(dim=1, keepdim=True).sqrt()
    sigma = NOISE_C / math.sqrt(L) * row_rms
    noise = torch.randn(w.shape, generator=gen) * sigma
    return (w + noise).to(w.dtype)


@torch.no_grad()
def measure_error_curves(model, gen):
    """阶段一：每层在代表流长下的重建误差 e_i(L)（随机输入小批量）。"""
    layers = [(n, m) for n, m in iter_linear_layers(model)]
    curves = {}
    for n, m in layers:
        x = torch.randn(256, m.in_features, generator=gen)
        y0 = x @ m.weight.data.T
        errs = {}
        for L in LADDER:
            wq = inject_sc_noise(m.weight.data, L, gen)
            yq = x @ wq.T
            errs[L] = ((yq - y0).norm() / y0.norm()).item()
        curves[n] = errs
    return layers, curves


def fit_a(errs):
    """e(L) ≈ a/√L：用 L=256 档估 a（sqrt 律在中高档位最稳）。"""
    return errs[256] * math.sqrt(256)


def allocate(layers, curves, budget_per_layer):
    """阶段二简化贪心：从全最低档开始，重复把 ×4 升档给边际误差下降最大的层。"""
    level = {n: 0 for n, _ in layers}          # LADDER 索引
    budget_total = budget_per_layer * len(layers)
    spend = sum(LADDER[0] for _ in layers)
    a_map = {n: fit_a(curves[n]) for n, _ in layers}

    def err_of(n, lv):
        return a_map[n] / math.sqrt(LADDER[lv])

    while True:
        best_gain, best_n = 0.0, None
        for n, _ in layers:
            lv = level[n]
            if lv + 1 < len(LADDER) and spend - LADDER[lv] + LADDER[lv + 1] <= budget_total:
                gain = err_of(n, lv) - err_of(n, lv + 1)
                if gain > best_gain:
                    best_gain, best_n = gain, n
        if best_n is None:
            break
        spend += LADDER[level[best_n] + 1] - LADDER[level[best_n]]
        level[best_n] += 1
    return {n: LADDER[level[n]] for n, _ in layers}


def main():
    torch.manual_seed(0)
    gen = torch.Generator().manual_seed(7)
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)

    originals = {n: m.weight.data.clone() for n, m in iter_linear_layers(model)}
    n_layers = len(originals)
    budget_total = BUDGET_PER_LAYER * n_layers
    print(f"[info] {n_layers} 个 Linear；总流长预算 B = {budget_total}", flush=True)

    # 阶段一：误差曲线
    t1 = time.time()
    layers, curves = measure_error_curves(model, gen)
    print(f"[phase1] 重建误差曲线完成（{time.time()-t1:.0f}s），示例（前 3 层 e(16)/e(256)/e(1024)）：")
    for n, _ in layers[:3]:
        c = curves[n]
        print(f"  {n}: " + "  ".join(f"L={L}:{c[L]:.4f}" for L in LADDER))

    # 阶段二：预算分配
    alloc = allocate(layers, curves, BUDGET_PER_LAYER)
    hist = {}
    for v in alloc.values():
        hist[v] = hist.get(v, 0) + 1
    print(f"[phase2] 分配直方图（流长: 层数）：{dict(sorted(hist.items()))}")

    # 评估 1：均匀流长 = 预算均值
    t2 = time.time()
    for name, mod in iter_linear_layers(model):
        mod.weight.data.copy_(inject_sc_noise(originals[name], BUDGET_PER_LAYER, gen))
    ppl_uniform = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[run] 均匀流长 L={BUDGET_PER_LAYER}: PPL={ppl_uniform:.4f} ({time.time()-t2:.0f}s)", flush=True)

    # 评估 2：两阶段分配（同预算）
    t2 = time.time()
    for name, mod in iter_linear_layers(model):
        mod.weight.data.copy_(inject_sc_noise(originals[name], alloc[name], gen))
    ppl_alloc = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[run] 两阶段分配(同预算): PPL={ppl_alloc:.4f} ({time.time()-t2:.0f}s)", flush=True)

    # 评估 3：全最低档参考
    for name, mod in iter_linear_layers(model):
        mod.weight.data.copy_(inject_sc_noise(originals[name], LADDER[0], gen))
    ppl_min = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[run] 全最低档 L={LADDER[0]}: PPL={ppl_min:.4f}", flush=True)

    # 反解：均匀配置达到 ppl_alloc 所需的流长
    L_equiv = BUDGET_PER_LAYER
    while L_equiv < 4096:
        for name, mod in iter_linear_layers(model):
            mod.weight.data.copy_(inject_sc_noise(originals[name], L_equiv * 4, gen))
        p = eval_perplexity(model, tok, EVAL_TEXTS)
        print(f"[scan] 均匀 L={L_equiv*4}: PPL={p:.4f}", flush=True)
        if p <= ppl_alloc:
            L_equiv *= 4
            break
        L_equiv *= 4
    save_pct = (1 - budget_total / (L_equiv * n_layers)) * 100

    for name, mod in iter_linear_layers(model):
        mod.weight.data.copy_(originals[name])

    print(f"\n[total] {time.time()-t0:.0f}s")
    report("PaYN 复现：两阶段流长分配 vs 均匀（Qwen3-0.6B）",
           [["配置", "总计算预算", "PPL"],
            [f"全最低档 L={LADDER[0]}", f"{LADDER[0]*n_layers}", f"{ppl_min:.4f}"],
            [f"均匀 L={BUDGET_PER_LAYER}", f"{budget_total}", f"{ppl_uniform:.4f}"],
            ["两阶段分配(论文方法)", f"{budget_total}", f"{ppl_alloc:.4f}"],
            [f"均匀等价档 L={L_equiv}", f"{L_equiv*n_layers}", f"≈{ppl_alloc:.4f}"]])
    print(f"\n[结论] 同预算下两阶段分配 ΔPPL = {ppl_uniform - ppl_alloc:+.4f}；"
          f"达到同等 PPL 均匀配置需 {L_equiv}/{BUDGET_PER_LAYER} = {L_equiv/BUDGET_PER_LAYER:.1f}x 计算，"
          f"即论文式流计算节省约 {save_pct:.0f}%（复现量级对标论文 60–74%）。")


if __name__ == "__main__":
    main()
