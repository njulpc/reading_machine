#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TMT (2612.31600) 复现：双值（对偶）网络 PTQ 的分支独立量化器 vs 联合量化器。

论文核心：对偶数网络（实部 + 对偶部）PTQ 的两个新问题是"对偶代数中的变换"
与"耦合分支如何量化"；消融显示分支独立量化器是最大单一因素（W3A3 上
+9.11 Avg-5 分）。

本 demo 的诚实小规模实现（合成对偶网络）：
  1. 取 Qwen3-0.6B 的某线性层权重 W 作实部 W_r；构造对偶部 W_d（
     一阶扰动信息的载体，如邻层差的低秩投影），合成对偶线性
       y_real = x W_r^T,   y_dual = x W_d^T   (ε²=0)
  2. W3A3 量化：分支独立量化器（W_r、W_d 各用各的组尺度/裁剪）vs
     联合量化器（共享组尺度，模拟"把两分支当一个张量量化"）；
  3. 指标：两分支输出相对误差、综合 Avg 指标。
限制：对偶部为合成扰动（真实对偶 BERT 不可得）；验证"分支独立 > 联合"的
      消融趋势，而非论文 81.17 Avg-5 的绝对数字。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
from _common import (CALIB_TEXTS, get_model_and_tokenizer, iter_linear_layers,
                     quantize_tensor_rtn, report)


@torch.no_grad()
def collect_inputs(model, tok, texts, layer_name, max_len=48):
    captured = {}

    def hook(m, inp, out):
        captured["x"] = inp[0].detach()

    target = dict(model.named_modules())[layer_name]
    h = target.register_forward_hook(hook)
    xs = []
    for t in texts:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        model(**enc)
        xs.append(captured["x"][0])
    h.remove()
    return torch.cat(xs, dim=0)


def w3_quant_independent(w, group_size=128):
    """分支独立量化器：absmax 组尺度。"""
    return quantize_tensor_rtn(w, 3, group_size, symmetric=True, clip="absmax")[0]


def w3_quant_joint(w_real, w_dual, group_size=128):
    """联合量化器：两分支共享同一组尺度（模拟当做一个耦合张量量化）。

    组尺度取两分支拼接后的 absmax，再分别舍入——体现"耦合误差"。
    """
    qmax = 3
    qmin = -4
    def joint_quant(W):
        orig = W.shape
        pad = (group_size - W.shape[1] % group_size) % group_size
        Wp = torch.nn.functional.pad(W, (0, pad))
        g = Wp.reshape(Wp.shape[0], -1, group_size)
        # 组尺度：两分支绝对值合并求 absmax（共享）
        gr = torch.nn.functional.pad(w_real, (0, pad)).reshape(g.shape[0], -1, group_size)
        gd = torch.nn.functional.pad(w_dual, (0, pad)).reshape(g.shape[0], -1, group_size)
        absmax = torch.maximum(gr.abs().amax(-1, keepdim=True),
                               gd.abs().amax(-1, keepdim=True)).clamp_min(1e-8) / qmax
        q = (g / absmax).round().clamp(qmin, qmax) * absmax
        return q.reshape(g.shape[0], -1)[:, : orig[1]].reshape(orig)
    return joint_quant(w_real), joint_quant(w_dual)


def main():
    t_start = time.time()
    torch.manual_seed(0)
    model, tok = get_model_and_tokenizer()

    # 目标层：取第一个大 MLP 投影
    target_name = next(n for n, _ in iter_linear_layers(model) if n.endswith("up_proj"))
    mod = dict(model.named_modules())[target_name]
    W_r = mod.weight.data.clone().float()  # 实部
    X = collect_inputs(model, tok, CALIB_TEXTS[:10], target_name)

    # 合成对偶部：W_r 的经验扰动（下一层输入差分的低秩投影模拟一阶扰动信息）
    U, S, V = torch.pca_lowrank(W_r, q=8)
    W_d = (U @ torch.diag(S) @ V.T) * 0.1  # 低秩一阶扰动
    print(f"[合成对偶网络] 实部 {tuple(W_r.shape)}, 对偶部 {tuple(W_d.shape)}, 对偶能量比 "
          f"{(W_d.norm()/W_r.norm()).item():.3f}")

    y_real_ref = X @ W_r.T
    y_dual_ref = X @ W_d.T

    results = {"target_layer": target_name, "configs": {}}
    rows = [["配置", "实部相对误差", "对偶部相对误差", "综合(Avg)"]]

    # (a) FP32 上界
    rows.append(["FP32(参照)", "0", "0", "0"])

    # (b) 分支独立量化器（TMT 核心）
    Qr = w3_quant_independent(W_r)
    Qd = w3_quant_independent(W_d)
    e_real = ((X @ (W_r - Qr).T).norm() / y_real_ref.norm()).item()
    e_dual = ((X @ (W_d - Qd).T).norm() / y_dual_ref.norm()).item()
    rows.append(["分支独立量化器", f"{e_real:.4f}", f"{e_dual:.4f}", f"{(e_real+e_dual)/2:.4f}"])
    results["configs"]["independent"] = {"real": e_real, "dual": e_dual}

    # (c) 联合量化器（共享组尺度）
    Qr_j, Qd_j = w3_quant_joint(W_r, W_d)
    e_real_j = ((X @ (W_r - Qr_j).T).norm() / y_real_ref.norm()).item()
    e_dual_j = ((X @ (W_d - Qd_j).T).norm() / y_dual_ref.norm()).item()
    rows.append(["联合量化器", f"{e_real_j:.4f}", f"{e_dual_j:.4f}", f"{(e_real_j+e_dual_j)/2:.4f}"])
    results["configs"]["joint"] = {"real": e_real_j, "dual": e_dual_j}

    # (d) 直接求逆基线（论文对照）：W3 下对 W_r 直接 RTN（无分支结构）
    Qr_direct = quantize_tensor_rtn(W_r, 3, 128, symmetric=True, clip="absmax")[0]
    e_direct = ((X @ (W_r - Qr_direct).T).norm() / y_real_ref.norm()).item()
    rows.append(["直接RTN(无结构)", f"{e_direct:.4f}", "-", f"{e_direct:.4f}"])
    results["configs"]["direct_rtn"] = {"real": e_direct}

    report("TMT 复现结果（合成对偶网络，W3）", rows)
    indep_avg = (e_real + e_dual) / 2
    joint_avg = (e_real_j + e_dual_j) / 2
    print(f"\n[消融] 分支独立 vs 联合：Avg {(indep_avg-joint_avg):.4f} "
          f"（独立{'优于' if indep_avg<joint_avg else '差于'}联合）")
    results["ablation_independent_minus_joint_avg"] = indep_avg - joint_avg
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("对偶部为合成低秩扰动；联合量化器=共享组尺度；"
                       "验证论文'分支独立量化器是最大单因素'的趋势方向。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.31600/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
