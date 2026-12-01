#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39696 — DIAPASON numerical diagnostic.

Audit 2026-12-02: 不一致. See README for formula corrections and
unimplemented paper steps. Qwen mode is not full paper reproduction.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def qat_self_distill(w_fp, x, bits=4, group=32, iters=800, lr=1e-3):
    """自蒸馏 QAT（LSQ 式 scale 参数化 + STE）。

    teacher = w_fp 的输出；student = 对称 int4 group 量化权重。
    对 per-group scale 做梯度下降：范围内 STE 梯度 round(w/s)-w/s，
    越界处返回饱和值，保证 s>0 且收敛稳定。
    """
    qmax = 2 ** (bits - 1) - 1
    d = w_fp.shape[0]
    group = min(group, w_fp.shape[1])  # 小矩阵时收缩 group 避免 reshape 失败
    cols=w_fp.shape[1]
    pad=(-cols)%group
    groups = np.pad(w_fp,((0,0),(0,pad))).reshape(d,-1,group)
    target = x @ w_fp
    s = np.maximum(np.abs(groups).max(axis=-1, keepdims=True) / qmax, 1e-8)
    losses = []
    for it in range(iters):
        wn = groups / s
        q = np.clip(np.round(wn), -qmax - 1, qmax)
        wq = (s * q).reshape(d, -1)[:,:cols]
        err = x @ wq - target
        losses.append(float(np.mean(err ** 2)))
        g_wq = np.pad(2.0 / err.size * (x.T @ err),((0,0),(0,pad))).reshape(d,-1,group)
        grad_s = np.where(wn < -qmax - 1, -(qmax + 1),
                          np.where(wn > qmax, qmax, np.round(wn) - wn))
        g_s = np.sum(g_wq * grad_s, axis=-1, keepdims=True)
        s = np.maximum(s - lr * g_s, 1e-8)
    wq = (s * np.clip(np.round(groups / s), -qmax - 1, qmax)).reshape(d,-1)[:,:cols]
    return wq, losses


def run_synthetic():
    rng = np.random.default_rng(7)
    d = 32
    w_fp = rng.standard_normal((d, d)) * 0.1
    x = qc.make_calib_acts(96, d, seed=7)
    w_ptq, _, _ = qc.quant_rtn_group(w_fp, bits=4, group_size=64, sym=True)
    w_qat, losses = qat_self_distill(w_fp, x, bits=4, group=64)
    e_ptq = qc.rel_err(x @ w_fp, x @ w_ptq)
    e_qat = qc.rel_err(x @ w_fp, x @ w_qat)
    print(f"w4_ptq_out_err={e_ptq:.5f}, w4_qat_self_distill_out_err={e_qat:.5f}")
    print(f"distill_loss first={losses[0]:.6f}, last={losses[-1]:.6f}")
    return {"ptq": e_ptq, "qat": e_qat}


def run_qwen():
    return qc.run_model_validation(Path(__file__).parent.name, globals())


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
