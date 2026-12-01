#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39032 — Reducing Memory Traffic in FP4 LLM Training 复现。

论文要点：在 producer 处就地 FP4 量化、consumer 处反量化，梯度/优化器状态
以 FP32 寄存器式累加，并用 two-microbatch 窗口限制 FP4 shadow 的生命周期，
从而在不破坏收敛的前提下显著降低训练显存流量。

本 demo 用两层 MLP 模拟 FP32 参考训练 vs producer-local FP4 训练。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def forward_fp32(w1, w2, x):
    h = np.maximum(x @ w1, 0)
    return h @ w2, h


def train_fp4(w1, w2, x, y, lr=1e-3, microbatches=2):
    """producer-local FP4：前向用 FP32 主权重；反向所需激活在 producer 处
    FP4 存储、consumer 处 dequant（FP4 shadow 仅存活于 microbatch 窗口内）；
    梯度以 FP64(=FP32 寄存器近似)累加。"""
    n = len(x)
    mb = n // microbatches
    g1 = np.zeros_like(w1)
    g2 = np.zeros_like(w2)
    for k in range(microbatches):
        xs, ys = x[k * mb : (k + 1) * mb], y[k * mb : (k + 1) * mb]
        h = np.maximum(xs @ w1, 0)
        hq, _ = qc.fp4_quant_dequant(h)  # producer-local FP4 shadow（仅窗口内存在）
        out = hq @ w2
        d = out - ys
        g2 += hq.T @ d / n  # 反向复用 FP4 激活（与参考同样按全 batch 归一）
        dh = d @ w2.T
        dh[xs @ w1 <= 0] = 0
        g1 += xs.T @ dh / n
    w1 -= lr * g1
    w2 -= lr * g2
    return w1, w2, g1, g2


def run_synthetic():
    rng = np.random.default_rng(2)
    d = 32
    x = rng.standard_normal((64, d))
    w1 = rng.standard_normal((d, d)) * 0.1
    w2 = rng.standard_normal((d, d)) * 0.1
    y = rng.standard_normal((64, d))
    w1r, w2r = w1.copy(), w2.copy()
    h = np.maximum(x @ w1r, 0)
    d_ = (h @ w2r - y)
    g2r = h.T @ d_ / len(x)
    dh = d_ @ w2r.T
    dh[x @ w1r <= 0] = 0
    g1r = x.T @ dh / len(x)
    w1r -= 1e-3 * g1r
    w2r -= 1e-3 * g2r
    w1q, w2q, g1q, g2q = train_fp4(w1.copy(), w2.copy(), x, y, microbatches=2)
    print(f"grad1_rel_err={qc.rel_err(g1r, g1q):.5f}, grad2_rel_err={qc.rel_err(g2r, g2q):.5f}")
    print(f"w1_update_rel_err={qc.rel_err(w1r, w1q):.6f}, w2_update_rel_err={qc.rel_err(w2r, w2q):.6f}")
    # 流量代理：FP4 shadow 占 4bit vs FP32 32bit，权重每窗口两次访问
    print(f"traffic_ratio_fp4_vs_fp32={4/32:.3f}")
    return {"grad1_err": qc.rel_err(g1r, g1q), "grad2_err": qc.rel_err(g2r, g2q)}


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
            wq, _ = qc.fp4_quant_dequant(w)
            print(f"qwen {n} fp4_rel_err={qc.rel_err(w, wq):.5f}")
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
