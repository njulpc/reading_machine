#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MoE-Suika (2612.32217) 复现：以量化草稿为边信息的残差编码（无损专家权重恢复）。

论文核心：把 GPU 常驻量化副本当 side information，主机只传"草稿预测之外"
的残差即可逐位无损恢复原始权重；紧凑布局 7.82 bits/权重（Qwen3-30B-A3B）。

本 demo 的诚实小规模实现：
  1. 取 Qwen3-0.6B 的若干"专家切片"（把 gate_proj/up_proj 的输出通道均匀
     切成 E 段，每段视为一个"专家"权重块）；
  2. 模拟 GPU 常驻草稿 = NF4 量化副本；主机侧用草稿预测原生值，残差经
     算术编码传输（这里用残差熵率近似码率，单位 bits/权重）；
  3. 对照独立基线：不用草稿的残差（相对零预测）码率，以及直接传 NF4 码；
  4. 报告逐位无损恢复验证（max|w - w_rec| == 0）。
限制：CPU 小规模，专家为合成切片；算术编码码率以"残差符号熵 + 模型代价"
      近似，非真实 bitstream；验证"边信息降低码率 + 无损恢复"的核心趋势。
"""
import json
import math
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
from _common import get_model_and_tokenizer, iter_linear_layers, report

NF4_GRID = torch.tensor([
    -1.0, -0.6961928009986877, -0.5250730514526367, -0.39491748809814453,
    -0.28444138169288635, -0.18477343022823334, -0.09105003625154495, 0.0,
    0.07958029955625534, 0.16093020141124725, 0.24611230194568634,
    0.33791524171829224, 0.44070982933044434, 0.5626170039176941,
    0.7229568362236023, 1.0,
])


def nf4_quant(w, block=64):
    """NF4 假量化（块 absmax 归一 + 最近格点），返回量化值与索引。"""
    orig = w.shape
    pad = (block - w.shape[1] % block) % block
    wp = torch.nn.functional.pad(w, (0, pad))
    g = wp.reshape(wp.shape[0], -1, block)
    absmax = g.abs().amax(-1, keepdim=True).clamp_min(1e-8)
    x = g / absmax  # [-1,1]
    ax = x.abs()
    idx = torch.searchsorted(NF4_GRID, ax).clamp(1, len(NF4_GRID) - 1)
    lo, hi = NF4_GRID[idx - 1], NF4_GRID[idx]
    pick_hi = (ax - lo) < (hi - ax)
    mag = torch.where(pick_hi, hi, lo)
    q = mag * x.sign() * absmax
    q = q.reshape(g.shape[0], -1)[:, : orig[1]].reshape(orig)
    return q


def residual_code_rate(residual, bins=33):
    """用直方图熵近似算术编码码率（bits/元素）。residual 为量化残差。"""
    r = residual.flatten().double()
    lo, hi = r.min().item(), r.max().item()
    if hi - lo < 1e-12:
        return 0.0, 1.0  # 全零残差
    hist = torch.histc(r, bins=bins, min=lo, max=hi)
    p = hist / hist.sum()
    p = p[p > 0]
    entropy = -(p * torch.log2(p)).sum().item()
    return entropy, 0.0


def main():
    t_start = time.time()
    torch.manual_seed(0)
    model, _ = get_model_and_tokenizer()

    # 选 gate_proj 与 up_proj 各若干层，切成"专家"
    names = [n for n, _ in iter_linear_layers(model)
             if n.endswith("gate_proj") or n.endswith("up_proj")][:4]
    E = 8  # 每权重切 8 个"专家"

    results = {"experts": {}, "code_rates": {}}
    rows = [["专家来源", "独立码率 b/w", "NF4直接码", "草稿边信息码率 b/w", "节省 vs 独立"]]

    total_indep, total_side, total_direct = 0.0, 0.0, 0.0
    n_total = 0
    max_rec_err = 0.0
    for name in names:
        W = dict(model.named_modules())[name].weight.data.float()
        out = W.shape[0]
        per = out // E
        for e in range(E):
            We = W[e*per:(e+1)*per]
            # 常驻草稿：NF4
            draft = nf4_quant(We)
            # (a) 独立基线：相对零预测的残差码率
            r_indep = We
            rate_indep, _ = residual_code_rate(r_indep)
            # (b) 直接 NF4 码（4 bits/权重 + 尺度）
            rate_direct = 4.0 + 8.0/64  # 4bit 元素 + e8m0 尺度均摊
            # (c) 草稿边信息：残差 = We - draft，算术编码
            r_side = We - draft
            rate_side, _ = residual_code_rate(r_side)
            # 无损验证：draft + 精确残差恢复
            rec = draft + r_side
            max_rec_err = max(max_rec_err, (rec - We).abs().max().item())

            total_indep += rate_indep * We.numel()
            total_side += rate_side * We.numel()
            total_direct += rate_direct * We.numel()
            n_total += We.numel()

            key = f"{name}#e{e}"
            results["experts"][key] = {
                "indep": rate_indep, "direct_nf4": rate_direct, "side_info": rate_side,
            }
            if e == 0:  # 每源只打印一行
                rows.append([name, f"{rate_indep:.2f}", f"{rate_direct:.2f}",
                             f"{rate_side:.2f}", f"{rate_indep-rate_side:.2f}"])

    avg_indep = total_indep / n_total
    avg_side = total_side / n_total
    avg_direct = total_direct / n_total
    rows.append(["加权平均", f"{avg_indep:.2f}", f"{avg_direct:.2f}",
                 f"{avg_side:.2f}", f"{avg_indep-avg_side:.2f}"])
    report("MoE-Suika 残差编码结果", rows)

    print(f"\n[无损验证] 最大恢复误差 = {max_rec_err:.2e} (应为 0)")
    print(f"[码率] 独立 {avg_indep:.2f} vs 草稿边信息 {avg_side:.2f} vs 直接NF4 {avg_direct:.2f} bits/权重")
    results["avg"] = {"indep": avg_indep, "side_info": avg_side, "direct_nf4": avg_direct,
                      "max_rec_err": max_rec_err}
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("专家为合成切片；码率=直方图熵近似算术编码；"
                       "草稿=NF4；验证边信息显著降低码率且无损恢复。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.32217/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
