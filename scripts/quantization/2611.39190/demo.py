#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39190 — CMPQ numerical diagnostic.

Audit 2026-12-02: 部分一致. See README for formula corrections and
unimplemented paper steps. Qwen mode is not full paper reproduction.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def noise_augmented_hessian(x, x_ref, alpha=1.0):
    """Paper Eq.12, paired [tokens,input] arrays, trace-normalized full covariance."""
    if x.shape != x_ref.shape:
        raise ValueError("paired inputs must have identical shape")
    h = qc.hessian_from_acts(x)
    delta=x-x_ref
    v=qc.hessian_from_acts(delta)
    return h+alpha*np.trace(h)/(np.trace(v)+1e-12)*v


def gptq_div_damped(w, batches, bits=4, alpha=1.0):
    x_ref,x=batches
    return qc.gptq_lite(w,noise_augmented_hessian(x,x_ref,alpha),bits=bits,group_size=128)


def run_synthetic():
    rng = np.random.default_rng(5)
    d = 48
    w = rng.standard_normal((d, d)) * 0.08
    b1 = rng.standard_normal((64, d))
    b2 = b1 + rng.standard_normal((64, d)) * 0.15  # 分布漂移批次
    x_test = rng.standard_normal((128, d)) * 1.3 + 0.2  # 分布外测试批次
    h = qc.hessian_from_acts(b2)
    w_std = qc.gptq_lite(w, h, bits=4, damp=0.01)
    w_cmpq = gptq_div_damped(w, [b1, b2], bits=4, alpha=2.0)
    e_std = qc.rel_err(x_test @ w, x_test @ w_std)
    e_cmpq = qc.rel_err(x_test @ w, x_test @ w_cmpq)
    print(f"ood_output_err_gptq_std={e_std:.5f}, gptq_div_damped={e_cmpq:.5f}")
    return {"std": e_std, "cmpq": e_cmpq}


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
