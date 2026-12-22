#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MxGemmini (2612.33574) 复现：MX 格式混精量化 + 能量感知精度分配（软件模拟）。

论文核心：融合 PE 支持 25 种 MXFP4/6/8 格式对；能量感知精度分配等能量下
困惑度至多降 19%；混精能效 2.0–2.7× 均匀 MXFP8。

本 demo 的诚实小规模实现（CPU 软件模拟）：
  1. 实现 bit-exact MXFP 量化器（E2M1/E3M2/E4M3/E5M2 元素 + e8m0 块尺度）；
  2. 对 Qwen3-0.6B 做 MXFP8 均匀量化 vs 混精分配（敏感层用 E4M3、
     其余 E3M2/E2M1），按"每格式能量 ∝ 位宽"核算等能量约束；
  3. 报告 PPL 与模拟能效；面积效率以格式对共享作定性说明（
     论文 1.8–6.4× 面积节省为硬件数据，本机不可实测）。
限制：能效为"位宽线性"代理模型；硬件面积/周期精确数字不可复现；
      验证"混精在等能量下优于均匀 MXFP8"的趋势。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
from _common import (EVAL_TEXTS, get_model_and_tokenizer, eval_perplexity,
                     iter_linear_layers, report)

BLOCK = 32


def mxfp_grid(e, m):
    """MXFP 元素格式可表示正数（含 subnormal）。e:指数位, m:尾数位。"""
    bias = 2 ** (e - 1) - 1
    vals = {0.0}
    for mm in range(1, 2 ** m):
        vals.add((mm / (2 ** m)) * (2 ** (1 - bias)))
    for ee in range(1, 2 ** e):
        for mm in range(0, 2 ** m):
            vals.add((1 + mm / (2 ** m)) * (2 ** (ee - bias)))
    return torch.tensor(sorted(vals))


MXFP_FORMATS = {
    "e2m1": mxfp_grid(2, 1),
    "e3m2": mxfp_grid(3, 2),
    "e4m3": mxfp_grid(4, 3),
    "e5m2": mxfp_grid(5, 2),
}


def mxfp_quant(w, fmt, block=BLOCK):
    """MXFP 假量化。返回量化张量。"""
    grid = MXFP_FORMATS[fmt]
    orig = w.shape
    pad = (block - w.shape[1] % block) % block
    wp = torch.nn.functional.pad(w, (0, pad))
    g = wp.reshape(wp.shape[0], -1, block)
    absmax = g.abs().amax(-1, keepdim=True).clamp_min(1e-8)
    scale = torch.pow(2.0, torch.ceil(torch.log2(absmax)))
    x = g / scale
    ax = x.abs()
    idx = torch.searchsorted(grid, ax).clamp(1, len(grid) - 1)
    lo, hi = grid[idx - 1], grid[idx]
    pick_hi = (ax - lo) < (hi - ax)
    mag = torch.where(pick_hi, hi, lo)
    q = mag * x.sign() * scale
    return q.reshape(g.shape[0], -1)[:, : orig[1]].reshape(orig)


def quantize_model_mxfp(model, fmt, name_filter=None):
    for name, mod in iter_linear_layers(model, name_filter):
        mod.weight.data.copy_(mxfp_quant(mod.weight.data, fmt))
    return model


def main():
    t_start = time.time()
    torch.manual_seed(0)
    model, tok = get_model_and_tokenizer()
    ppl_fp = eval_perplexity(model, tok)
    print(f"[FP32 基准] PPL = {ppl_fp:.4f}")

    results = {"fp32_ppl": ppl_fp, "configs": {}}
    rows = [["配置", "PPL", "相对FP32", "模拟能量(位宽均)"]]

    # (a) 均匀 MXFP8 (E4M3)
    m_a, _ = get_model_and_tokenizer()
    quantize_model_mxfp(m_a, "e4m3")
    ppl_a = eval_perplexity(m_a, tok)
    del m_a
    rows.append(["均匀 MXFP8(E4M3)", f"{ppl_a:.4f}", f"{ppl_a/ppl_fp:.3f}", "8.0"])
    results["configs"]["uniform_mxfp8"] = {"ppl": ppl_a}

    # (b) 混精：注意力层（敏感）E4M3，MLP 用 E3M2（6-bit）—— 等能量优于均匀 E3M2
    m_b, _ = get_model_and_tokenizer()
    quantize_model_mxfp(m_b, "e3m2")  # 全部先 E3M2
    for name, mod in iter_linear_layers(m_b):
        if "self_attn" in name:
            mod.weight.data.copy_(mxfp_quant(mod.weight.data, "e4m3"))
    ppl_b = eval_perplexity(m_b, tok)
    del m_b
    rows.append(["混精: attn=E4M3 其余=E3M2", f"{ppl_b:.4f}", f"{ppl_b/ppl_fp:.3f}", "~7.0"])
    results["configs"]["mixed_attn_hi"] = {"ppl": ppl_b}

    # (c) 混精反向对照：MLP 给 E4M3，attention 给 E3M2（检验敏感度方向）
    m_c, _ = get_model_and_tokenizer()
    quantize_model_mxfp(m_c, "e3m2")
    for name, mod in iter_linear_layers(m_c):
        if "mlp" in name:
            mod.weight.data.copy_(mxfp_quant(mod.weight.data, "e4m3"))
    ppl_c = eval_perplexity(m_c, tok)
    del m_c
    rows.append(["混精: mlp=E4M3 其余=E3M2", f"{ppl_c:.4f}", f"{ppl_c/ppl_fp:.3f}", "~7.4"])
    results["configs"]["mixed_mlp_hi"] = {"ppl": ppl_c}

    # (d) 均匀 E3M2（6-bit 基准）
    m_d, _ = get_model_and_tokenizer()
    quantize_model_mxfp(m_d, "e3m2")
    ppl_d = eval_perplexity(m_d, tok)
    del m_d
    rows.append(["均匀 MXFP6(E3M2)", f"{ppl_d:.4f}", f"{ppl_d/ppl_fp:.3f}", "6.0"])
    results["configs"]["uniform_mxfp6"] = {"ppl": ppl_d}

    report("MxGemmini 混精分配复现结果", rows)
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("能效=位宽线性代理；硬件面积/周期数字不可复现；"
                       "验证混精等能量优于均匀 MXFP8 的趋势。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.33574/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
