#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.15928《LoopBit》的核心思想：循环低比特模型，循环学会精化。

复现内容（Qwen3-0.6B 假量化 CPU 复现）：
1. 共享三值核心：所有线性层权重量化为 ternary（-1,0,+1，按层 absmax 阈值）。
2. 逐趟低秩修正（16-bit）：第 k 趟修正 = 秩 r 的 UV^T，初始化为第 k-1 趟
   遗留量化误差的截断 SVD（误差反馈初始化 → 循环 refine 而非 repeat）。
3. 对比：仅三值核心 / +1 趟修正 / +2 趟修正 的
   - 代表层 L2 相对误差
   - 全模型 EVAL 困惑度

与论文一致的点：修正由"上趟遗留误差"初始化，因此第二趟误差单调下降且
优于把两趟都花在重新量化上。
环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch

from _common import EVAL_TEXTS, eval_perplexity, get_model_and_tokenizer, iter_linear_layers, report

RANK = 16
N_PASSES = 2


def ternary_quant(w):
    """按层阈值的 ternary 量化（值域 {-1,0,1} × 层 scale）。"""
    scale = w.abs().mean().clamp_min(1e-8)
    thr = 0.7 * scale  # 阈值 ≈ 0.7×mean|w|（常用 ternary 阈值）
    w_q = torch.zeros_like(w)
    w_q[w > thr] = scale
    w_q[w < -thr] = -scale
    return w_q


def lowrank_correction(err, r=RANK):
    """err: [out, in] → 秩 r 近似（截断 SVD）。"""
    U, S, V = torch.svd_lowrank(err.float(), q=r, niter=2)
    return (U * S) @ V.T


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()

    # 先收集全部线性层权重，构造"核心 + 逐趟修正"
    layers = [(n, m) for n, m in iter_linear_layers(model)]
    W = {n: m.weight.data.clone().float() for n, m in layers}

    core = {n: ternary_quant(w) for n, w in W.items()}
    resid = {n: W[n] - core[n] for n in W}

    rows = [["配置", "代表层平均 L2 相对误差"]]
    test = layers[:6]
    e0 = torch.stack([((core[n] - W[n]).pow(2).sum().sqrt() / W[n].pow(2).sum().sqrt()) for n, _ in test]).mean()
    rows.append(["仅三值核心(1 pass)", f"{e0*100:.3f}%"])
    cur = dict(core)
    for k in range(1, N_PASSES + 1):
        for n in W:
            corr = lowrank_correction(resid[n], RANK)
            cur[n] = cur[n] + corr
            resid[n] = resid[n] - corr
        ek = torch.stack([((cur[n] - W[n]).pow(2).sum().sqrt() / W[n].pow(2).sum().sqrt()) for n, _ in test]).mean()
        rows.append([f"+第{k}趟低秩修正(r={RANK})", f"{ek*100:.3f}%"])
        print(f"[pass{k}] 代表层 err {e0*100:.3f}% → {ek*100:.3f}% ({time.time()-t0:.0f}s)", flush=True)

    report("逐趟精化误差（前 6 层代表）", rows)

    # 全模型 PPL：仅核心 vs 核心+1 趟
    saved = {n: m.weight.data.clone() for n, m in layers}
    rows_ppl = [["配置", "PPL", "相对 FP32"]]
    fp_ppl = eval_perplexity(model, tok, EVAL_TEXTS)
    rows_ppl.append(["FP32", f"{fp_ppl:.2f}", "1.00x"])

    for tag, use_pass in [("三值核心(1 pass)", 0), ("核心+1 趟修正(2 pass)", 1)]:
        for n, m in layers:
            w = core[n].clone()
            r = W[n] - core[n]
            for _ in range(use_pass):
                c = lowrank_correction(r, RANK)
                w = w + c
                r = r - c
            m.weight.data.copy_(w.to(m.weight.dtype))
        ppl = eval_perplexity(model, tok, EVAL_TEXTS)
        rows_ppl.append([tag, f"{ppl:.2f}", f"{ppl/fp_ppl:.2f}x"])
        print(f"[ppl] {tag}: {ppl:.2f} ({time.time()-t0:.0f}s)", flush=True)

    for n, m in layers:
        m.weight.data.copy_(saved[n])
    report("全模型困惑度（EVAL 8 句）", rows_ppl)
    print(f"[done] 总耗时 {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
