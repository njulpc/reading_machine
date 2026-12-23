#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DepthQuant (2612.36908) 复现：深度误差传播驱动的混合精度位分配小规模验证。

论文核心：单层敏感度方法漏掉更深层信息——相似的单层量化误差在模型输出处
产生很不同的响应；DepthQuant 用"精度变化在下一层引发的响应"（短深度打分）
与"误差对模型输出的影响"（全深度分配）驱动位分配。

本 demo 在 Qwen3-0.6B 上的诚实小规模实现（前 10 个 Linear，平均 3 bit 预算）：
  1. 单层层信号（基线）：逐层量化后的校准损失增量（Hessian 感知类基线）；
  2. 深度信号（DepthQuant 思想）：
     - 短深度响应：层 i 降精度后层 i+1 输出变化的范数；
     - 全深度分配：层 i 降精度后模型最终 logits 的变化范数；
     - 最终信号 = 短深度 × 全深度（响应经输出端放大量的修正）；
  3. 贪心分配：在平均 3-bit 预算下逐 bit 给"深度信号收益"最大的层；
  4. 对照：均匀 3-bit 与同预算下"单层层信号"贪心分配。
指标：校准损失与评估困惑度。
限制：深度信号以输出范数变化近似（论文为更精细的响应打分）；层数限 10。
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
def calib_baseline(model, tok, texts, max_len=48):
    tot, cnt = 0.0, 0
    logits_ref = []
    for t in texts[:6]:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        out = model(**enc, labels=enc["input_ids"])
        tot += out.loss.item(); cnt += 1
        logits_ref.append(out.logits.float())
    return tot / cnt, logits_ref


@torch.no_grad()
def depth_signals(model, tok, texts, n_layers=10, max_len=48):
    """对每个层：单层信号 / 短深度响应 / 全深度响应。"""
    named = [(n, m) for n, m in iter_linear_layers(model)][:n_layers]
    next_named = dict(iter_linear_layers(model))

    base_loss, logits_ref = calib_baseline(model, tok, texts)

    # 预存全部权重与"下一层"引用
    saved = {n: m.weight.data.clone() for n, m in named}
    named_all = dict(iter_linear_layers(model))
    order = [n for n, _ in named]
    next_layer = {}
    for i, n in enumerate(order[:-1]):
        next_layer[n] = order[i + 1]

    sig_single, sig_short, sig_full = {}, {}, {}
    for n, m in named:
        W = saved[n]
        Wq = quantize_tensor_rtn(W, bits=2, group_size=128)[0]
        m.weight.data = Wq
        # 单层信号：校准损失增量
        loss_q, logits_q = calib_baseline(model, tok, texts)
        sig_single[n] = max(loss_q - base_loss, 1e-8)
        # 全深度响应：最终 logits 变化（逐文本 Frobenius 范数均值）
        full = sum((lq - lr).norm().item() for lq, lr in zip(logits_q, logits_ref)) / len(logits_ref)
        sig_full[n] = full + 1e-8
        # 短深度响应：下一层输出范数变化（hook 捕获下一层输入=本层输出）
        if n in next_layer:
            cap = {}
            nm = named_all[next_layer[n]]
            h = nm.register_forward_hook(lambda mod, i, o: cap.__setitem__('x', i[0].detach()))
            diffs = []
            Wn = saved[n]
            m.weight.data = Wn  # FP 前向
            for t in texts[:3]:
                enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
                model(**enc)
                x_fp = cap["x"].clone()
                m.weight.data = Wq
                model(**enc)
                x_q = cap["x"]
                diffs.append((x_q - x_fp).norm().item())
            h.remove()
            m.weight.data = Wn
            sig_short[n] = sum(diffs) / len(diffs) + 1e-8
        else:
            sig_short[n] = sig_full[n]
        m.weight.data = W
    return named, sig_single, sig_short, sig_full, base_loss


def greedy_alloc(names, signal, avg_target):
    bits = {n: BITS_GRID[0] for n in names}
    total = BITS_GRID[0] * len(names)
    target = avg_target * len(names)
    while total < target:
        opts = [n for n in names if BITS_GRID.index(bits[n]) + 1 < len(BITS_GRID)]
        if not opts:
            break
        cand = max(opts, key=lambda n: signal[n] / bits[n])
        bits[cand] = BITS_GRID[BITS_GRID.index(bits[cand]) + 1]
        total += 1
    return bits


@torch.no_grad()
def apply_and_ppl(model, tok, bits_map):
    saved = {}
    for n, m in iter_linear_layers(model):
        if n in bits_map:
            saved[n] = m.weight.data.clone()
            m.weight.data = quantize_tensor_rtn(m.weight.data, bits=bits_map[n],
                                                group_size=128)[0]
    ppl = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    named_d = dict(iter_linear_layers(model))
    for n, w in saved.items():
        named_d[n].weight.data = w
    return ppl


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    ppl_fp32 = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    print(f"[FP32 基准] PPL = {ppl_fp32:.4f}")

    named, s_single, s_short, s_full, base_loss = depth_signals(model, tok, CALIB_TEXTS, n_layers=10)
    names = [n for n, _ in named]
    # DepthQuant 信号 = 短深度 × 全深度（深度传播修正）
    s_depth = {n: s_short[n] * s_full[n] for n in names}
    print(f"[信号] 单层范围 {min(s_single.values()):.4f}~{max(s_single.values()):.4f}; "
          f"深度范围 {min(s_depth.values()):.2e}~{max(s_depth.values()):.2e}")

    results = {"model": "Qwen/Qwen3-0.6B", "fp32_ppl": ppl_fp32}
    configs = {
        "uniform3": {n: 3 for n in names},
        "greedy_single": greedy_alloc(names, s_single, 3.0),
        "greedy_depth": greedy_alloc(names, s_depth, 3.0),
    }
    rows = [("FP32 基准", f"{ppl_fp32:.3f}", "-")]
    for key, bmap in configs.items():
        ppl = apply_and_ppl(model, tok, bmap)
        results[key] = {"ppl": ppl, "bits": bmap}
        rows.append((f"平均3bit {key}", f"{ppl:.3f}", f"{len(bmap)}层"))
        print(f"  {key}: PPL={ppl:.3f}")

    report("DepthQuant 深度误差传播位分配 小规模复现", rows)
    results["limit"] = "深度信号=范数变化近似；10 层；预算 3 bit"
    results["elapsed_sec"] = time.time() - t0
    json.dump(results, open("results.json", "w"), ensure_ascii=False, indent=1)
    print("[done] results.json 已写入")


if __name__ == "__main__":
    main()
