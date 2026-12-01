#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39103 — ReCoNav numerical diagnostic.

Audit 2026-12-02: 部分一致. See README for formula corrections and
unimplemented paper steps. Qwen mode is not full paper reproduction.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def activation_weighted_compensation(w, x, bits=4, rank=8):
    """对激活加权W4残差做截断SVD，再映回权重空间。"""
    dq = qc.quant_rtn_group(w.T, bits=bits, group_size=128)[0].T
    residual = w - dq
    _, values, vt = np.linalg.svd(x, full_matrices=False)
    keep = values > max(values[0]*1e-5, 1e-12)
    values, vt = values[keep][:1024], vt[keep][:1024]
    weighted = values[:,None] * (vt @ residual)
    u, sig, v = np.linalg.svd(weighted, full_matrices=False)
    r=min(rank,len(sig))
    comp = (vt.T / values) @ ((u[:,:r]*sig[:r]) @ v[:r])
    w_comp = dq + comp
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
