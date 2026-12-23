#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Selection-Regret (2612.36310) 复现：教师相对选择后悔目标的小规模验证。

论文核心：选择型模型（SAM 2 的 predicted-IoU 头）的量化失败模式是"硬选择
退化"而非候选质量退化——8 bit 时选择准确率已崩而候选质量几乎无损；提出
教师相对选择后悔目标：只惩罚量化选择器相对全精度教师额外损失的选择质量。

本 demo 在 Qwen3-0.6B 上的迁移实现（LLM 的"硬选择" = 下一 token 的 argmax）：
  1. 诊断（对应论文受控精度扫描）：逐层做 W8/W4/W2 量化，测量"硬选择"
     （逐位置 top-1 与 FP 模型一致率）与"候选质量"（top-5 重叠率）的分离——
     验证选择退化早于质量退化的现象是否存在；
  2. 后悔目标驱动的混合精度分配：层敏感度 = 该层量化造成的 top-1 一致率
     损失（即"选择后悔"），对照敏感度 = 该层量化造成的 logits MSE（传统
     质量信号）；两种信号分别驱动平均 3-bit 贪心分配；
  3. 对照：均匀 3-bit。
指标：校准集 top-1 一致率与评估困惑度。
限制：LLM 下一 token 选择是论文选择头机制的类比；位宽联合学习简化为
      敏感度贪心分配。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-24/scripts/quantization")

import torch
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, iter_linear_layers, quantize_tensor_rtn,
                     report)

DEVICE = "cpu"
BITS_GRID = [2, 3, 4, 8]


@torch.no_grad()
def choice_stats(model, tok, texts, max_len=48):
    """返回逐文本 (top1_ids, top5_sets, logits)。副本用于一致率计算。"""
    outs = []
    for t in texts[:6]:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        logits = model(**enc).logits.float()[0]  # [T, V]
        outs.append(logits)
    return outs


def agreement(ref_logits, q_logits):
    """top-1 一致率（硬选择）与 top-5 重叠率（候选质量）。"""
    t1, t5 = 0.0, 0.0
    n = 0
    for lr, lq in zip(ref_logits, q_logits):
        a1 = lr.argmax(-1)
        b1 = lq.argmax(-1)
        t1 += (a1 == b1).float().mean().item()
        a5 = lr.topk(5, dim=-1).indices
        b5 = lq.topk(5, dim=-1).indices
        for i in range(a5.shape[0]):
            t5 += len(set(a5[i].tolist()) & set(b5[i].tolist())) / 5.0
        n += a5.shape[0]
    return t1 / len(ref_logits), t5 / n


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    ppl_fp32 = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    ref_logits = choice_stats(model, tok, CALIB_TEXTS)
    print(f"[FP32 基准] PPL = {ppl_fp32:.4f}")

    named = [(n, m) for n, m in iter_linear_layers(model)][:10]
    saved = {n: m.weight.data.clone() for n, m in named}

    # 1) 受控精度扫描：逐层 W8/W4/W2
    print("[诊断] 逐层精度扫描（选择 vs 质量分离）")
    diag = {}
    for bits in [8, 4, 2]:
        d_choice, d_quality = [], []
        for n, m in named:
            m.weight.data = quantize_tensor_rtn(saved[n], bits=bits, group_size=128)[0]
            q_logits = choice_stats(model, tok, CALIB_TEXTS)
            c1, c5 = agreement(ref_logits, q_logits)
            d_choice.append(c1)
            d_quality.append(c5)
            m.weight.data = saved[n]
        diag[bits] = {"top1_agree": sum(d_choice) / len(d_choice),
                      "top5_overlap": sum(d_quality) / len(d_quality)}
        print(f"  W{bits}: top-1 一致率 {diag[bits]['top1_agree']:.4f}, "
              f"top-5 重叠 {diag[bits]['top5_overlap']:.4f}")

    # 2) 后悔目标 vs 传统信号的混合精度分配
    s_regret, s_mse = {}, {}
    for n, m in named:
        m.weight.data = quantize_tensor_rtn(saved[n], bits=3, group_size=128)[0]
        q_logits = choice_stats(model, tok, CALIB_TEXTS)
        c1, _ = agreement(ref_logits, q_logits)
        s_regret[n] = max(1.0 - c1, 1e-6)  # 选择后悔
        mse = sum((lq - lr).pow(2).mean().item() for lr, lq in zip(ref_logits, q_logits))
        s_mse[n] = mse + 1e-12
        m.weight.data = saved[n]

    def alloc(signal):
        bits = {n: 2 for n, _ in named}
        total = 2 * len(bits)
        while total < 3 * len(bits):
            opts = [n for n in bits if BITS_GRID.index(bits[n]) + 1 < len(BITS_GRID)]
            cand = max(opts, key=lambda n: signal[n] / bits[n])
            bits[cand] = BITS_GRID[BITS_GRID.index(bits[cand]) + 1]
            total += 1
        return bits

    def apply_ppl(bmap):
        for n, m in named:
            if n in bmap:
                m.weight.data = quantize_tensor_rtn(saved[n], bits=bmap[n], group_size=128)[0]
        ppl = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
        c1, _ = agreement(ref_logits, choice_stats(model, tok, CALIB_TEXTS))
        for n, m in named:
            m.weight.data = saved[n]
        return ppl, c1

    rows = [("FP32 基准", f"{ppl_fp32:.3f}", "top-1 一致率 1.000（参考）")]
    results = {"model": "Qwen/Qwen3-0.6B", "fp32_ppl": ppl_fp32, "diag": diag}
    for key, sig in [("uniform", None), ("regret", s_regret), ("mse", s_mse)]:
        bmap = {n: 3 for n, _ in named} if sig is None else alloc(sig)
        ppl, c1 = apply_ppl(bmap)
        results[key] = {"ppl": ppl, "top1_agree": c1, "bits": bmap}
        rows.append((f"平均3bit {key}", f"{ppl:.3f}", f"top-1 一致率 {c1:.4f}"))
        print(f"  {key}: PPL={ppl:.3f}, top-1={c1:.4f}")

    report("选择后悔目标 小规模复现", rows)
    results["limit"] = "LLM top-1 选择类比 SAM2 选择头；位宽联合学习→敏感度贪心"
    results["elapsed_sec"] = time.time() - t0
    json.dump(results, open("results.json", "w"), ensure_ascii=False, indent=1)
    print("[done] results.json 已写入")


if __name__ == "__main__":
    main()
