#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.14305《Price, Don't Erase: An Amplitude Budget That Generalizes Per-Token Normalization》。

论文主张：transformer 块入口的 per-token 归一化把幅度信息抹除（erase），
训练损失于是把无界激活 outlier（attention sink） parked 在因果注意力的结构不动点，
这正是 naive 低比特激活量化崩溃的根源；正确做法是"定价"幅度而非"抹除"幅度。

复现实验（Qwen3-0.6B，CPU）：
1. 统计诊断：前向采集所有 Linear 输入激活的 per-channel 幅度分布，
   量化 attention-sink outlier 的严重程度（最大通道幅度 / 中位通道幅度）。
2. 崩溃复现：对 Linear 输入做 naive per-tensor 动态 INT8(absmax) 量化，
   困惑度应显著恶化（论文：INT8 也会崩）。
3. 修复对照：
   a. per-token 量化（等价于逐 token 归一化的量化语义）——好转；
   b. per-tensor + 幅度截断（clamp 到 99.9 分位，相当于给 outlier"定价"上限）——验证
      "幅度本身不是功能必需，极端幅度才是崩溃原因"的论文论断。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch

from _common import EVAL_TEXTS, eval_perplexity, get_model_and_tokenizer, iter_linear_layers, report

QMAX = 127
CLIP_Q = 0.999          # clamp 分位（幅度预算）


def quant_act(x, mode):
    """x: [B, T, Fin] Linear 输入。mode: tensor|token|tensor_clip"""
    if mode == "tensor":
        s = x.abs().amax() / QMAX
        return (x / s).round().clamp(-QMAX, QMAX) * s
    if mode == "token":
        s = x.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / QMAX
        return (x / s).round().clamp(-QMAX, QMAX) * s
    if mode == "tensor_clip":
        flat = x.abs().flatten()
        k = max(1, int(flat.numel() * CLIP_Q))
        amax = torch.kthvalue(flat, k).values
        s = (amax / QMAX).clamp_min(1e-8)
        return (x / s).round().clamp(-QMAX, QMAX) * s
    raise ValueError(mode)


@torch.no_grad()
def collect_stats(model, tok):
    """采集 Linear 输入的 per-channel 幅度统计。"""
    stats = {}   # name -> running per-channel absmax [Fin]
    def mk_hook(name):
        def h(mod, inp):
            x = inp[0].float()
            if x.dim() == 2:
                x = x.unsqueeze(0)
            cm = x.abs().amax(dim=(0, 1))
            if name in stats:
                stats[name] = torch.maximum(stats[name], cm)
            else:
                stats[name] = cm
        return h
    hooks = [mod.register_forward_pre_hook(mk_hook(n)) for n, mod in iter_linear_layers(model)]
    for t in EVAL_TEXTS:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=64)
        model(**enc)
    for h in hooks:
        h.remove()
    return stats


@torch.no_grad()
def eval_with_act_quant(model, tok, mode):
    def mk_hook():
        def h(mod, inp):
            x = inp[0]
            return (quant_act(x.float(), mode),)
        return h
    hooks = [mod.register_forward_pre_hook(mk_hook()) for _, mod in iter_linear_layers(model)]
    ppl = eval_perplexity(model, tok, EVAL_TEXTS)
    for h in hooks:
        h.remove()
    return ppl


def main():
    torch.manual_seed(0)
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)

    # 1) outlier 统计
    ts = time.time()
    stats = collect_stats(model, tok)
    all_cm = torch.cat([v for v in stats.values()])
    med = all_cm.median()
    mx = all_cm.max()
    print(f"[stats] {len(stats)} 个 Linear 输入激活通道统计（{time.time()-ts:.0f}s）")
    print(f"[stats] 全局：max channel absmax = {mx:.1f}, median = {med:.3f}, ratio = {(mx/med).item():.1f}x")
    worst = sorted(stats.items(), key=lambda kv: kv[1].max(), reverse=True)[:5]
    for n, cm in worst:
        print(f"  {n}: max={cm.max().item():.1f} median={cm.median().item():.3f} ratio={(cm.max()/cm.median()).item():.0f}x")

    # 2) FP32 基线 + 三种量化
    ppl_fp32 = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[baseline] FP32 PPL = {ppl_fp32:.4f}", flush=True)

    rows = [["激活量化方式", "PPL", "ΔPPL vs FP32", "相对劣化"]]
    for mode, label in [("tensor", "naive per-tensor INT8(absmax)"),
                        ("token", "per-token INT8(absmax)"),
                        ("tensor_clip", f"per-tensor INT8 + 幅度截断({CLIP_Q} 分位)")]:
        tp = time.time()
        ppl = eval_with_act_quant(model, tok, mode)
        rows.append([label, f"{ppl:.4f}", f"{ppl-ppl_fp32:+.4f}", f"{ppl/ppl_fp32:.4f}x"])
        print(f"[run] {label}: PPL={ppl:.4f} ({time.time()-tp:.0f}s)", flush=True)

    print(f"\n[total] {time.time()-t0:.0f}s")
    report("AnchorNorm 复现：激活 outlier 与 INT8 崩溃（Qwen3-0.6B）", rows)


if __name__ == "__main__":
    main()
