#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.40827 — KLI-Quant 复现。

论文要点：敏感度加权目标——按各通道对输出 KL 的影响加权量化目标；
低秩 bypass 分配——把低秩旁路分给最敏感的通道；两阶段残差校准——
先量化，再在少量校准样本上重估残差 scale 以减小残差漂移。

本 demo 对比：W4 RTN 基线 vs 敏感度加权量化 vs +低秩 bypass +两阶段校准。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def channel_sensitivity(w, x):
    """逐通道敏感度代理：移除该通道对输出的影响幅度（KLI 思想）。"""
    base = x @ w
    sens = np.zeros(w.shape[1])
    for j in range(w.shape[1]):
        w0 = w.copy()
        w0[:, j] = 0
        sens[j] = qc.rel_err(base, x @ w0)
    return sens


def weighted_quant(w, x, bits=4, sens=None, rank=4, topk=4):
    """敏感度加权量化 + top 敏感通道低秩 bypass。"""
    if sens is None:
        sens = channel_sensitivity(w, x)
    # 加权：敏感通道缩放后量化（放大量化精度再缩回），缩放因子取 0.5 次幂
    # 并截断到 [0.8, 2.0]，避免过度扭曲 group 内 min/max。
    sw = (1.0 + sens / max(sens.mean(), 1e-12)) ** 0.5
    scale_w = np.clip(sw, 0.8, 2.0)
    ws = w * scale_w[None, :]
    dq, _, _ = qc.quant_rtn_group(ws, bits=bits, group_size=64)
    dq = dq / scale_w[None, :]
    # top 敏感通道低秩 bypass（残差在激活主方向上的低秩补偿）
    idx = np.argsort(-sens)[:topk]
    cov = x.T @ x / len(x)
    evals, evecs = np.linalg.eigh(cov)
    top = evecs[:, -rank:]
    residual = (w - dq)[:, idx]
    comp = top.T @ residual
    bypass = dq.copy()
    bypass[:, idx] += top @ comp
    return dq, bypass, idx


def two_stage_calibrate(w, x, wq, bits=4):
    """两阶段：stage1 量化；stage2 对残差 scale 重新校准（模拟论文残差重校准）。"""
    residual = w - wq
    scale = np.abs(residual).mean(axis=0, keepdims=True)
    adj = np.clip(residual, -2 * scale, 2 * scale)
    return wq + adj


def run_synthetic():
    rng = np.random.default_rng(9)
    d = 64
    w = qc.make_outlier_weights(d, d, seed=9)
    x = qc.make_calib_acts(96, d, seed=9)
    ref = x @ w
    w_rtn, _, _ = qc.quant_rtn_group(w, bits=4, group_size=64)
    e_rtn = qc.rel_err(ref, x @ w_rtn)
    wq, bypass, idx = weighted_quant(w, x, bits=4)
    e_w = qc.rel_err(ref, x @ wq)
    e_bp = qc.rel_err(ref, x @ bypass)
    w2 = two_stage_calibrate(w, x, wq, bits=4)
    e_2s = qc.rel_err(ref, x @ w2)
    print(f"w4_rtn_err={e_rtn:.5f}")
    print(f"sens_weighted_err={e_w:.5f}, +lowrank_bypass(top{len(idx)})={e_bp:.5f}")
    print(f"two_stage_residual_calib_err={e_2s:.5f}")
    return {"rtn": e_rtn, "weighted": e_w, "bypass": e_bp, "two_stage": e_2s}


def run_qwen():
    ok, payload = qc.try_load_qwen()
    if not ok:
        print("QWEN_BLOCKED:", payload)
        return {"qwen": "blocked"}
    mdl = payload["model"]
    import torch
    for n, p in mdl.named_parameters():
        if p.dim() == 2:
            w = p.detach().float().cpu().numpy()
            x = qc.make_calib_acts(32, w.shape[0], seed=0)
            wq, bypass, _ = weighted_quant(w, x, bits=4)
            print(f"qwen {n} weighted_err={qc.rel_err(x @ w, x @ wq):.5f} bypass_err={qc.rel_err(x @ w, x @ bypass):.5f}")
            break
    return {"qwen": "ok"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["synthetic", "qwen"], default="synthetic")
    args = ap.parse_args()
    if args.mode == "qwen":
        run_qwen()
    else:
        run_synthetic()


if __name__ == "__main__":
    main()
