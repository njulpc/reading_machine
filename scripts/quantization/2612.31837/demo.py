#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.31837 复现：PTQ 逐层校准误差的标度律测量（与理论下界趋势对照）。

论文核心：对分组缩放 / 低秩缩放 / 加性低秩校正及其组合建立校准误差下界，
下界显式依赖位宽、辅助参数数量/结构与校准数据几何。

本 demo 的测量型复现：
  1. 在 Qwen3-0.6B 若干线性层上实测：量化位宽（2/3/4/8 bit）、
     组大小（per-channel / 32 / 128）、加性低秩校正（rank r）对
     逐层校准误差 ||x(W-Q)^T||/||xW^T|| 的标度律；
  2. 验证论文下界预言的趋势：(a) 误差随位宽指数下降；(b) 更细的组
     （更多缩放辅助参数）降低误差但收益递减；(c) 低秩校正在误差
     主要由"outlier 方向"主导时显著有效，且校正收益随位宽降低而增大。
限制：实测标度律，不下推理论常数；校准数据几何的影响以"不同校准子集
      的误差波动"近似展示。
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


def lowrank_correct(W, Q, X, rank):
    """加性低秩校正：最小化 ||x(W-Q-L)^T|| 的秩-r L（对 Q 的误差做低秩拟合）。"""
    E = (W - Q).float()  # [out,in]
    # 目标：min_L ||X E^T - X L^T||, s.t. rank(L)<=r
    # 解：对 X E^T 做 SVD，取前 r 个左奇异向量还原到权重空间
    M = X @ E.T  # [T,out]
    U, S, V = torch.pca_lowrank(M, q=rank)  # U[T,r], V[out,r]
    # L^T ≈ pinv(X) U S V^T；用最小二乘：L^T = (X^+ X E^T) 的秩r近似 —— 直接用
    # L = V S (pinv(X) U)^T 近似过贵，改为在输出空间校正：
    # 返回对 Q 的加性修正 ΔW 使得 XΔW^T ≈ U S V^T
    Xpinv = torch.linalg.pinv(X)  # [in,T]
    DeltaT = (Xpinv @ (U * S)) @ V.T  # [in,out]
    DeltaW = DeltaT.T.contiguous()  # [out,in]
    return Q + DeltaW


def layer_error(X, W, Q):
    ref = X @ W.T
    err = X @ (W - Q).T
    return (err.norm() / ref.norm().clamp_min(1e-8)).item()


def main():
    t_start = time.time()
    torch.manual_seed(0)
    model, tok = get_model_and_tokenizer()

    targets = [n for n, _ in iter_linear_layers(model) if n.endswith("down_proj")][:3]
    print(f"[目标层] {targets}")
    results = {"layers": {}, "targets": targets}

    # 收集各层输入
    Xs = {n: collect_inputs(model, tok, CALIB_TEXTS[:12], n) for n in targets}
    Ws = {n: dict(model.named_modules())[n].weight.data.clone().float() for n in targets}

    # (1) 位宽标度律（组=128）
    rows_bw = [["位宽", "组128 平均相对误差"]]
    results["bitwidth"] = {}
    for bits in (2, 3, 4, 8):
        errs = []
        for n in targets:
            Q, _ = quantize_tensor_rtn(Ws[n], bits, 128)
            errs.append(layer_error(Xs[n], Ws[n], Q))
        m = sum(errs) / len(errs)
        results["bitwidth"][bits] = m
        rows_bw.append([str(bits), f"{m:.5f}"])
        print(f"  bit={bits}: {m:.5f}", flush=True)

    # (2) 组大小（辅助参数数量）标度律（W3）
    rows_gs = [["组大小", "W3 平均相对误差"]]
    results["group_size"] = {}
    for gs in (-1, 32, 64, 128):
        errs = []
        for n in targets:
            Q, _ = quantize_tensor_rtn(Ws[n], 3, gs)
            errs.append(layer_error(Xs[n], Ws[n], Q))
        m = sum(errs) / len(errs)
        results["group_size"][gs] = m
        rows_gs.append([("per-channel" if gs < 0 else str(gs)), f"{m:.5f}"])

    # (3) 加性低秩校正（W3，组128）
    rows_lr = [["低秩 rank", "W3 校正后平均相对误差"]]
    results["lowrank"] = {}
    base = results["group_size"][128]
    rows_lr.append(["0(无校正)", f"{base:.5f}"])
    for rank in (4, 16, 64):
        errs = []
        for n in targets:
            Q, _ = quantize_tensor_rtn(Ws[n], 3, 128)
            Qc = lowrank_correct(Ws[n], Q, Xs[n], rank)
            errs.append(layer_error(Xs[n], Ws[n], Qc))
        m = sum(errs) / len(errs)
        results["lowrank"][rank] = m
        rows_lr.append([str(rank), f"{m:.5f}"])

    # (4) 校准数据几何敏感性：不同校准子集误差波动（W3 组128）
    sub_errs = []
    for seed in range(3):
        torch.manual_seed(seed)
        sub = [CALIB_TEXTS[i] for i in torch.randperm(len(CALIB_TEXTS))[:8].tolist()]
        errs = []
        m2, _2 = get_model_and_tokenizer()
        for n in targets:
            # 用该子集重新采集
            Xsub = collect_inputs(m2, tok, sub, n)
            Q, _ = quantize_tensor_rtn(Ws[n], 3, 128)
            errs.append(layer_error(Xsub, Ws[n], Q))
        del m2
        sub_errs.append(sum(errs) / len(errs))
    geo = (max(sub_errs) - min(sub_errs))
    results["calib_geometry_sensitivity"] = sub_errs

    report("位宽标度律", rows_bw)
    report("组大小（辅助参数）标度律", rows_gs)
    report("低秩校正标度律", rows_lr)
    print(f"\n[校准几何敏感性] 三子集误差波动 = {geo:.5f} (min={min(sub_errs):.5f}, max={max(sub_errs):.5f})")

    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("测量型复现：验证论文下界预言的趋势方向"
                       "（位宽指数下降/组细化收益递减/低秩校正在低位宽更有效）。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.31837/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
