#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39696 — DIAPASON 复现。

论文要点：自蒸馏式 QAT——量化学生直接从自身全精度副本（teacher 即
未量化模型）蒸馏，无需外部教师；用 STE(straight-through estimator)
让量化感知参数在蒸馏损失下微调，弥合 PTQ 的精度落差。

实现说明：小规模 NumPy 版本采用 LSQ 式可学习 group scale + STE rounding
直传做自蒸馏（蒸馏目标为 FP 模型输出）。该形式与论文的“量化感知微调 +
自蒸馏”目标一致，但用 scale 参数化替代全权重微调以保证小张量上的稳定收敛，
两者差异在 README 中如实记录。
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
    groups = w_fp.reshape(d, -1, group)
    target = x @ w_fp
    s = np.maximum(np.abs(groups).max(axis=-1, keepdims=True) / qmax, 1e-8)
    losses = []
    for it in range(iters):
        wn = groups / s
        q = np.clip(np.round(wn), -qmax - 1, qmax)
        wq = (s * q).reshape(d, d)
        err = x @ wq - target
        losses.append(float(np.mean(err ** 2)))
        g_wq = (2.0 / err.size * (x.T @ err)).reshape(d, -1, group)
        grad_s = np.where(wn < -qmax - 1, -(qmax + 1),
                          np.where(wn > qmax, qmax, np.round(wn) - wn))
        g_s = np.sum(g_wq * grad_s, axis=-1, keepdims=True)
        s = np.maximum(s - lr * g_s, 1e-8)
    wq = (s * np.clip(np.round(groups / s), -qmax - 1, qmax)).reshape(d, d)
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
            wq, losses = qat_self_distill(w, x, bits=4, group=64, iters=200)
            print(f"qwen {n} qat_out_err={qc.rel_err(x @ w, x @ wq):.5f}, loss {losses[0]:.2e}->{losses[-1]:.2e}")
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
