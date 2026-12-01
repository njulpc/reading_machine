#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39201 — NestMSQ numerical diagnostic.

Audit 2026-12-02: 部分一致. See README for formula corrections and
unimplemented paper steps. Qwen mode is not full paper reproduction.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def nested_scale(w, group_size=64):
    """INT8逐输出通道尺度；INT4取有符号高位前缀的bin中点。"""
    s8, z8 = _group_params(w, 8, group_size)
    # 嵌套：int4 的 step = 2^(8-4) 倍 int8 step，落在同一 grid 上
    return s8, z8, 8, 4


def _group_params(w, bits, gs):
    # Paper Eq.6: one scale per output channel (last axis in x@w layout).
    return np.maximum(np.abs(w).max(axis=0,keepdims=True)/127,1e-8), 0


def _nested_dequant(w, bits, gs, s8, z8):
    parent=np.clip(np.round(w/s8),-128,127).astype(np.int16)
    if bits == 8:
        return s8*parent
    if bits == 4:
        return s8*(16*np.floor_divide(parent,16)+7.5)
    raise ValueError("nested view must be 4 or 8 bits")


def mode_err(w, x, wb, ab, gs):
    s8, z8 = _group_params(w, 8, gs)
    wq = _nested_dequant(w, wb, gs, s8, z8)
    xq = qc.quant_tensor_rtn(x, ab)[0]
    return qc.rel_err(x @ w, xq @ wq)


def run_synthetic():
    rng = np.random.default_rng(6)
    w = qc.make_outlier_weights(64, 64, seed=6)
    x = qc.make_calib_acts(128, 64, seed=6)
    res = {}
    for mode in ((4, 4), (8, 8), (4, 16), (8, 16)):
        e = mode_err(w, x, mode[0], mode[1], 64)
        res[f"W{mode[0]}A{mode[1]}"] = e
        print(f"mode W{mode[0]}A{mode[1]}: out_rel_err={e:.5f}")
    print("nested scales 一次校准，四种模式共享。")
    return res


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
