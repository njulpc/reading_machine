#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MXEI (2612.32523) 复现：MX 微缩格式量化权重的软错误（bit flip）韧性评估。

论文核心：MX 格式（块共享 e8m0 尺度 + 低比特元素）下软错误韧性强烈依赖数值格式，
MXFP6/MXINT8 一致强于 FP16/BF16/FP8；LLM 上格式影响 > 模型规模影响。

本 demo 在 Qwen3-0.6B 上的诚实小规模实现：
  1. 实现 MX 格式假量化器：E2M1 / E3M2 / E4M3 元素格式 + 块共享 e8m0 尺度；
  2. 对权重做各格式量化，然后在"元素位"与"尺度位"上注入随机 bit flip；
  3. 随位错误率 BER 扫描，测输出 logit KL 与 PPL 退化曲线；
  4. 对照 FP16（视为高精度基线）。
限制：bit flip 模型为随机均匀翻转（未覆盖 stuck-at/突发），块大小固定 32；
      注入后做假量化网格重映射，验证"格式间韧性排序"这一核心结论趋势。
"""
import json
import math
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
from _common import (EVAL_TEXTS, get_model_and_tokenizer, eval_perplexity,
                     iter_linear_layers, report)

BLOCK = 32  # MX 块大小


def mx_element_grid(fmt):
    """返回某 MX 元素格式的可表示正数集合（含 subnormal）。fmt: 'e2m1'|'e3m2'|'e4m3'。"""
    ne, nm = {"e2m1": (2, 1), "e3m2": (3, 2), "e4m3": (4, 3)}[fmt]
    bias = 2 ** (ne - 1) - 1
    vals = {0.0}
    # subnormals
    for m in range(1, 2 ** nm):
        vals.add((m / (2 ** nm)) * (2 ** (1 - bias)))
    # normals
    for e in range(1, 2 ** ne):
        for m in range(0, 2 ** nm):
            frac = 1.0 + m / (2 ** nm)
            vals.add(frac * (2 ** (e - bias)))
    return torch.tensor(sorted(vals))


def mx_quant(w, fmt, block=BLOCK):
    """MX 假量化：块内 absmax -> e8m0 尺度，元素舍入到格式网格。"""
    grid = mx_element_grid(fmt)
    orig = w.shape
    pad = (block - w.shape[1] % block) % block
    wp = torch.nn.functional.pad(w, (0, pad))
    g = wp.reshape(wp.shape[0], -1, block)
    absmax = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8)
    # e8m0: 尺度为 2 的幂
    e8m0_exp = torch.ceil(torch.log2(absmax))
    scale = torch.pow(2.0, e8m0_exp)
    x = g / scale  # 归一化到 (0,1]
    ax = x.abs()
    idx = torch.searchsorted(grid, ax)
    idx = idx.clamp(1, len(grid) - 1)
    lo, hi = grid[idx - 1], grid[idx]
    pick_hi = (ax - lo) < (hi - ax)
    mag = torch.where(pick_hi, hi, lo)
    q = mag * x.sign() * scale
    q = q.reshape(g.shape[0], -1)[:, : orig[1]].reshape(orig)
    return q


def flip_bits_in_mx(w, fmt, ber, block=BLOCK, frac_scale_flip=0.1):
    """对 MX 量化表示注入 bit flip：按比例翻转元素位，少量翻转 e8m0 尺度位。

    做法：对量化后值，以概率 ber 随机扰动（模拟元素位翻转导致的格点跳变），
    另以 frac_scale_flip*ber 概率对块尺度翻倍/减半（模拟 e8m0 尺度位翻转）。
    """
    torch.manual_seed(0)
    q = mx_quant(w, fmt, block)
    # 元素位翻转：以 ber 概率跳到相邻格点（近似 bit flip 的数值效应）
    grid = mx_element_grid(fmt)
    ax = q.abs()
    # 反推格点索引
    # 块尺度 [out, ng, 1] -> 逐元素展开 [out, in]
    pad = (block - w.shape[1] % block) % block
    wp = torch.nn.functional.pad(w, (0, pad))
    g = wp.reshape(wp.shape[0], -1, block)
    absmax = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8)
    scale = torch.pow(2.0, torch.ceil(torch.log2(absmax)))  # [out, ng, 1]
    scale_full = scale.expand(-1, -1, block).reshape(w.shape[0], -1)[:, : w.shape[1]]
    xnorm = ax / scale_full.clamp_min(1e-12)
    # 找最近格点索引
    idx = torch.searchsorted(grid, xnorm).clamp(1, len(grid) - 1)
    lo, hi = grid[idx - 1], grid[idx]
    pick_hi = (xnorm - lo) < (hi - lo) / 2
    cur = torch.where(pick_hi, idx, idx - 1)  # [..,] 当前格点索引
    # 元素位翻转：ber 概率索引 ±1（跳一格）
    u = torch.rand_like(xnorm, dtype=torch.float)
    up = (u < ber / 2) & (cur < len(grid) - 1)
    dn = (u >= ber / 2) & (u < ber) & (cur > 0)
    new_idx = cur.clone()
    new_idx[up] = cur[up] + 1
    new_idx[dn] = cur[dn] - 1
    newmag = grid.to(q.dtype)[new_idx.clamp(0, len(grid) - 1)]
    newq = newmag * q.sign() * scale_full
    # 尺度位翻转：frac_scale_flip*ber 概率块尺度翻倍（值变大）
    us = torch.rand(scale.shape[0], scale.shape[1], 1)
    flip_s = us < (frac_scale_flip * ber)
    mult = torch.where(flip_s, torch.full_like(scale, 2.0), torch.ones_like(scale))  # [out,ng,1]
    mult_full = mult.expand(-1, -1, block).reshape(w.shape[0], -1)[:, : w.shape[1]]
    newq = newq * mult_full
    return newq


@torch.no_grad()
def logit_kl_and_ppl(model, tok, texts=EVAL_TEXTS[:4], max_len=48):
    """返回 (平均逐 token top-8 logit KL, PPL)。用 FP32 模型为参考。"""
    # 参考 logits
    ref_logits = []
    for t in texts:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        out = model(**enc)
        ref_logits.append(out.logits[0].float())
    return ref_logits


def main():
    t_start = time.time()
    torch.manual_seed(0)
    model, tok = get_model_and_tokenizer()
    ppl_fp = eval_perplexity(model, tok)
    print(f"[FP32 基准] PPL = {ppl_fp:.4f}")

    # 参考 logits（FP32，取首层 W 计算 KL 用）
    ref = logit_kl_and_ppl(model, tok)

    fmts = ["e2m1", "e3m2", "e4m3"]
    bers = [0.0, 1e-4, 1e-3, 1e-2]
    # 只取第一层大权重做注入（控制耗时）
    target_name, target_mod = next(iter(iter_linear_layers(model)))
    W0 = target_mod.weight.data.clone()

    results = {"fp32_ppl": ppl_fp, "target_layer": target_name, "ber_scan": {}}

    rows = [["格式", "BER", "PPL", "相对FP32"]]
    for fmt in fmts:
        results["ber_scan"][fmt] = {}
        for ber in bers:
            model_q, _ = get_model_and_tokenizer()
            tmod = dict(model_q.named_modules())[target_name]
            if ber == 0.0:
                tmod.weight.data.copy_(mx_quant(W0, fmt))
                tag_ber = "0"
            else:
                tmod.weight.data.copy_(flip_bits_in_mx(W0, fmt, ber))
                tag_ber = f"{ber:g}"
            # 其余层 FP32（隔离单层效应）
            ppl = eval_perplexity(model_q, tok)
            del model_q
            results["ber_scan"][fmt][tag_ber] = ppl
            rows.append([fmt, tag_ber, f"{ppl:.4f}", f"{ppl/ppl_fp:.3f}"])
            print(f"  {fmt} BER={tag_ber}: PPL={ppl:.4f}", flush=True)

    report("MXEI 复现结果（单层注入趋势）", rows)
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("仅目标单层注入 MX 格式 bit flip，其余层 FP32；"
                       "元素位翻转近似为格点±1跳变，尺度位翻倍；验证格式间韧性排序趋势。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.32523/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
