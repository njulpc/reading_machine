#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39201 — NestMSQ 复现。

论文要点：INT8 量化内嵌套 INT4——INT4 的量化刻度从 INT8 网格嵌套派生，
同一套 scale 支持 W4A4 / W8A8 / W4A16 / W8A16 多模式推理，
多模式共享校准结果、运行时按硬件能力切换模式。

本 demo 实现嵌套 scale 派生并评估四种模式的输出误差。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def nested_scale(w, group_size=64):
    """一次校准：INT8 group scale；INT4 通过嵌套（scale 减半、零点对齐）派生。"""
    s8, z8 = _group_params(w, 8, group_size)
    # 嵌套：int4 的 step = 2^(8-4) 倍 int8 step，落在同一 grid 上
    return s8, z8, 8, 4


def _group_params(w, bits, gs):
    g = _groups(w, gs)
    wmin = g.min(axis=1)
    wmax = g.max(axis=1)
    scale = np.maximum((wmax - wmin) / (2 ** bits - 1), 1e-8)
    zero = np.round(wmin / scale).clip(0, 2 ** bits - 1)
    return scale, zero


def _groups(w, gs):
    pad = (gs - w.shape[-1] % gs) % gs
    wp = np.pad(w, [(0, 0)] * (w.ndim - 1) + [(0, pad)])
    return wp.reshape(-1, gs)


def _nested_dequant(w, bits, gs, s8, z8):
    g = _groups(w, gs)
    if bits == 8:
        scale, zero = s8, z8
    else:  # bits == 4：嵌套 int4 = int8 grid 上每 16 个刻度取 1 个
        scale, zero = s8 * 16.0, np.round(z8 / 16.0).clip(0, 15)
    q = np.round(g / scale[:, None] + 0).clip(0, 2 ** bits - 1)
    q = np.round(g / scale[:, None] - zero[:, None]).clip(0, 2 ** bits - 1)
    dq = (q + zero[:, None]) * scale[:, None]
    return dq.reshape(w.shape[:-1] + (dq.shape[-1],))[..., : w.shape[-1]]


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
            for mode in ((4, 4), (8, 16)):
                e = mode_err(w, x, mode[0], mode[1], 64)
                print(f"qwen {n} W{mode[0]}A{mode[1]} err={e:.5f}")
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
