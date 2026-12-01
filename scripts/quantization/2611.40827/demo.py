#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.40827 — KLI-Quant numerical diagnostic.

Audit 2026-12-02: 部分一致. See README for formula corrections and
unimplemented paper steps. Qwen mode is not full paper reproduction.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def channel_sensitivity(w, x):
    """逐通道敏感度代理：移除该通道对输出的影响幅度（KLI 思想）。"""
    # Local output-energy proxy only; paper requires downstream Jacobian metric G.
    return np.linalg.norm(x@w,axis=0)


def weighted_quant(w, x, bits=4, sens=None, rank=4, topk=4):
    """Paper Stage 1 with diagonal G proxy; return residual-only and bypass sum.

    Output layout x@w. No dense float residual is secretly added after quantization.
    """
    x4=qc.fp4_quant_dequant(x)[0]
    delta=x-x4
    sensitivity=np.ones(w.shape[1]) if sens is None else np.maximum(sens,1e-8)
    root=np.sqrt(sensitivity)
    # Equivalent nonzero left singular space without forming large covariance roots.
    weighted=(delta@w)*root
    _,_,vt=np.linalg.svd(weighted,full_matrices=False)
    r=min(rank,len(vt)); basis=vt[:r].T
    low=((w*root)@basis)@(basis.T/root)
    residual=w-low
    q=qc.fp4_quant_dequant(residual)[0]
    return q,q+low,np.arange(r)


def two_stage_calibrate(w, x, wq, bits=4):
    """Bounded scale search surrogate for JSC; keeps all residual weights on FP4 grids."""
    x4=qc.fp4_quant_dequant(x)[0]
    candidates=[qc.fp4_quant_dequant(w*factor)[0]/factor for factor in (0.8,1.0,1.2)]
    return min(candidates,key=lambda q: np.linalg.norm(x4@(w-q)))


def run_synthetic():
    rng = np.random.default_rng(9)
    d = 64
    w = qc.make_outlier_weights(d, d, seed=9)
    x = qc.make_calib_acts(96, d, seed=9)
    ref = x @ w
    w_rtn, _, _ = qc.quant_rtn_group(w, bits=4, group_size=64)
    e_rtn = qc.rel_err(ref, x @ w_rtn)
    wq, bypass, idx = weighted_quant(w, x, bits=4)
    e_w = qc.rel_err(ref, qc.fp4_quant_dequant(x)[0] @ wq)
    low = bypass-wq
    x4 = qc.fp4_quant_dequant(x)[0]
    e_bp = qc.rel_err(ref, x4 @ wq + x @ low)
    w2 = two_stage_calibrate(w-low, x, wq, bits=4)
    e_2s = qc.rel_err(ref, x4 @ w2 + x @ low)
    print(f"w4_rtn_err={e_rtn:.5f}")
    print(f"residual_only_err={e_w:.5f}, +lowrank_bypass(top{len(idx)})={e_bp:.5f}")
    print(f"two_stage_residual_calib_err={e_2s:.5f}")
    return {"rtn": e_rtn, "weighted": e_w, "bypass": e_bp, "two_stage": e_2s}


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
