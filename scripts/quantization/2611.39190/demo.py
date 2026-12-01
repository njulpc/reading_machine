#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39190 — CMPQ 复现。

论文要点：GPTQ 的 Hessian 对角阻尼改为输入分布 divergence 感知——
不同校准批次的输入分布差异越大，对应维度的阻尼越强，
从而减少跨批次分布漂移下的过拟合补偿。

本 demo 对比固定阻尼 GPTQ vs divergence 加权阻尼 GPTQ 在分布外批次上的误差。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def batch_divergences(batches):
    """各校准批次相对平均分布的 KL 散度（按维求和近似）。"""
    p = [qc.softmax_np(b) for b in batches]
    avg = np.mean(p, axis=0) + 1e-12
    divs = []
    for q in p:
        divs.append(np.sum(q * np.log((q + 1e-12) / avg), axis=0))
    return np.mean(divs, axis=0)  # 每维平均 divergence


def gptq_div_damped(w, batches, bits=4, alpha=2.0):
    """CMPQ 式：Hessian 阻尼项 = base * (1 + alpha * div_j)。"""
    h_full = qc.hessian_from_acts(np.concatenate(batches))
    div = batch_divergences(batches)
    diag = np.diag(h_full).copy()
    diag[diag <= 0] = 1e-8
    damp_vec = 0.01 * diag * (1.0 + alpha * div / max(div.mean(), 1e-12))
    h = h_full + np.diag(damp_vec)
    hinv = np.linalg.inv(h)
    wq = w.copy().astype(np.float64)
    qmax = 2 ** bits - 1
    for j in range(w.shape[0]):
        col = wq[j]
        scale = max((col.max() - col.min()) / qmax, 1e-8)
        q = np.round((col - col.min()) / scale).clip(0, qmax)
        dq = col.min() + q * scale
        err = (col - dq) / max(hinv[j, j], 1e-8)
        if j + 1 < w.shape[0]:
            wq[j + 1 :] -= np.outer(hinv[j + 1 :, j], err)
        wq[j] = dq
    return wq


def run_synthetic():
    rng = np.random.default_rng(5)
    d = 48
    w = rng.standard_normal((d, d)) * 0.08
    b1 = rng.standard_normal((64, d))
    b2 = rng.standard_normal((64, d)) * 1.6 + 0.4  # 分布漂移批次
    x_test = rng.standard_normal((128, d)) * 1.3 + 0.2  # 分布外测试批次
    h = qc.hessian_from_acts(np.concatenate([b1, b2]))
    w_std = qc.gptq_lite(w, h, bits=4, damp=0.01)
    w_cmpq = gptq_div_damped(w, [b1, b2], bits=4, alpha=2.0)
    e_std = qc.rel_err(x_test @ w, x_test @ w_std)
    e_cmpq = qc.rel_err(x_test @ w, x_test @ w_cmpq)
    print(f"ood_output_err_gptq_std={e_std:.5f}, gptq_div_damped={e_cmpq:.5f}")
    return {"std": e_std, "cmpq": e_cmpq}


def run_qwen():
    ok, payload = qc.try_load_qwen()
    if not ok:
        print("QWEN_BLOCKED:", payload)
        return {"qwen": "blocked"}
    mdl = payload["model"]
    import torch
    for n, p in mdl.named_parameters():
        if p.dim() == 2:
            w = p.detach().float().cpu().numpy().T
            x = qc.make_calib_acts(64, w.shape[0], seed=0)
            h = qc.hessian_from_acts(x)
            wq = qc.gptq_lite(w, h, bits=4, damp=0.01)
            print(f"qwen {n} gptq_w4_rel_err={qc.rel_err(w, wq):.5f}")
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
