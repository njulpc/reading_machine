#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39103 — ReCoNav 复现。

论文要点：低比特 backbone 之上，用 activation-weighted SVD 计算低秩补偿项，
并用不确定性触发器（entropy over softmax 输出）决定哪些样本需要
补偿路径，从而把额外计算花在真正困难的输入上。

本 demo：W4 RTN 主干 + 激活加权低秩补偿 + 不确定性触发。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def activation_weighted_compensation(w, x, bits=4, rank=8):
    """对 W4 残差做激活加权低秩补偿：残差投影到激活协方差主方向。"""
    dq, _, _ = qc.quant_rtn_group(w, bits=bits, group_size=64)
    residual = w - dq
    cov = x.T @ x / len(x)  # 激活二阶统计（加权方向）
    evals, evecs = np.linalg.eigh(cov)
    top = evecs[:, -rank:]
    comp = (top.T @ residual)  # 残差在激活主方向上的投影
    w_comp = dq + top @ comp
    return dq, w_comp


def uncertainty_trigger(logits, thresh):
    """softmax 熵触发：熵高于阈值 -> 走补偿路径。"""
    p = qc.softmax_np(logits)
    ent = -np.sum(p * np.log(p + 1e-12), axis=-1)
    return ent > thresh, ent


def run_synthetic():
    rng = np.random.default_rng(3)
    w = qc.make_outlier_weights(64, 64, seed=3)
    x_easy = rng.standard_normal((64, 64)) * 0.5
    x_hard = qc.make_calib_acts(64, 64, seed=3)
    dq, w_comp = activation_weighted_compensation(w, x_hard)
    err_base = qc.rel_err(w, dq)
    err_comp = qc.rel_err(w, w_comp)
    print(f"w4_rtn_err={err_base:.5f}, w4+lowrank_comp_err={err_comp:.5f}")
    logits_easy = x_easy @ w
    logits_hard = x_hard @ w
    _, e2 = uncertainty_trigger(logits_hard, 0.0)
    thresh = float(np.percentile(e2, 60))  # 以异常通道样本熵分布的 60 分位为触发阈值
    trig_easy, e1 = uncertainty_trigger(logits_easy, thresh)
    trig_hard, e2b = uncertainty_trigger(logits_hard, thresh)
    # 低方差平滑输入输出分布更均匀、熵更高（更不确定）→ 更多触发补偿；
    # 异常通道输入 softmax 更尖锐、熵更低（更自信）→ 更少触发。
    print(f"mean_entropy_smooth={e1.mean():.4f}, mean_entropy_outlier={e2b.mean():.4f}")
    print(f"trigger_rate_smooth={trig_easy.mean():.3f}, trigger_rate_outlier={trig_hard.mean():.3f}")
    return {"base_err": err_base, "comp_err": err_comp}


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
            dq, wc = activation_weighted_compensation(w, x)
            print(f"qwen {n} w4_err={qc.rel_err(w, dq):.5f} comp_err={qc.rel_err(w, wc):.5f}")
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
