#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VLA 低比特失败诊断 (2612.35884) 复现：层隔离 + 条件恢复协议的 LLM 迁移。

论文核心：配对闭环 episode 下的层隔离（逐层量化测损伤）与条件恢复（保该层
FP、量化其余测收益）回答不同问题；VLA 中敏感度高度集中于个别投影层。

本 demo 在 Qwen3-0.6B 上的迁移实现（W4 per-channel，前 12 个 Linear）：
  1. 层隔离：逐层单独量化，测量校准损失增量（损伤地图）；
  2. 条件恢复：Top-1 敏感层保持 FP、其余 11 层全部量化，测恢复后的损失；
  3. 对照：全部 12 层量化、全部 12 层 FP；
  4. 展示"隔离损伤最大层"与"保护该层的恢复收益"的对应/错位关系
     （论文的关键论点：两个协议测量的是不同的量）。
指标：校准损失增量（损伤）与恢复率。
限制：LLM 文本损失替代 VLA 闭环成功率；论文的配对 episode 协议简化为
      固定校准集。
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


@torch.no_grad()
def calib_loss(model, tok, texts, max_len=48):
    tot, cnt = 0.0, 0
    for t in texts[:6]:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        tot += model(**enc, labels=enc["input_ids"]).loss.item()
        cnt += 1
    return tot / cnt


@torch.no_grad()
def per_channel_quant(W, bits=4):
    """对称 per-channel（per-row）量化，对应论文的 symmetric per-channel rounding。"""
    s = W.abs().amax(dim=1, keepdim=True).clamp_min(1e-8)
    qmax = 2 ** (bits - 1) - 1
    return (W / s * qmax).round().clamp(-2 ** (bits - 1), qmax) / qmax * s


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    ppl_fp32 = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    base = calib_loss(model, tok, CALIB_TEXTS)
    print(f"[FP32] PPL={ppl_fp32:.4f}, 校准 loss={base:.4f}")

    named = [(n, m) for n, m in iter_linear_layers(model)][:12]
    saved = {n: m.weight.data.clone() for n, m in named}

    # 1) 层隔离
    iso = {}
    for n, m in named:
        m.weight.data = per_channel_quant(saved[n], bits=4)
        iso[n] = calib_loss(model, tok, CALIB_TEXTS) - base
        m.weight.data = saved[n]
    ranked = sorted(iso.items(), key=lambda kv: -kv[1])
    print("[层隔离] 损伤 Top3:", [(n.split('.')[-2], round(d, 4)) for n, d in ranked[:3]])

    # 2) 全量化 vs 保护 Top-1
    for n, m in named:
        m.weight.data = per_channel_quant(saved[n], bits=4)
    loss_allq = calib_loss(model, tok, CALIB_TEXTS)

    protect = ranked[0][0]
    named_d = dict(named)
    named_d[protect].weight.data = saved[protect]
    loss_prot = calib_loss(model, tok, CALIB_TEXTS)

    # 也测保护"隔离损伤最小层"的对照（错位演示）
    protect_min = ranked[-1][0]
    named_d[protect].weight.data = per_channel_quant(saved[protect], bits=4)
    named_d[protect_min].weight.data = saved[protect_min]
    loss_prot_min = calib_loss(model, tok, CALIB_TEXTS)
    for n, m in named:
        m.weight.data = saved[n]

    ppl_allq = None
    for n, m in named:
        m.weight.data = per_channel_quant(saved[n], bits=4)
    ppl_allq = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    for n, m in named:
        m.weight.data = saved[n]

    rows = [
        ("FP32 基准", f"{base:.4f} (calib)", f"PPL {ppl_fp32:.3f}"),
        ("全部 12 层 W4 per-channel", f"{loss_allq:.4f} (Δ={loss_allq-base:+.4f})", f"PPL {ppl_allq:.3f}"),
        (f"保护隔离Top1层 {protect.split('.')[-2]}", f"{loss_prot:.4f} (Δ={loss_prot-base:+.4f})",
         f"恢复 {(loss_allq-loss_prot)/(loss_allq-base)*100:.1f}% 损伤"),
        (f"保护隔离Top末层 {protect_min.split('.')[-2]}", f"{loss_prot_min:.4f} (Δ={loss_prot_min-base:+.4f})",
         f"恢复 {(loss_allq-loss_prot_min)/(loss_allq-base)*100:.1f}% 损伤"),
    ]
    report("VLA 层隔离+条件恢复协议（LLM 迁移）小规模复现", rows)
    results = {
        "model": "Qwen/Qwen3-0.6B", "fp32_ppl": ppl_fp32, "base_calib_loss": base,
        "isolation_deltas": {k: v for k, v in iso.items()},
        "all_w4_calib_loss": loss_allq, "all_w4_ppl": ppl_allq,
        "protect_top1": {"layer": protect, "calib_loss": loss_prot},
        "protect_last": {"layer": protect_min, "calib_loss": loss_prot_min},
        "limit": "LLM 文本损失替代闭环成功率；固定校准集替代配对 episode",
        "elapsed_sec": time.time() - t0,
    }
    json.dump(results, open("results.json", "w"), ensure_ascii=False, indent=1)
    print("[done] results.json 已写入")


if __name__ == "__main__":
    main()
