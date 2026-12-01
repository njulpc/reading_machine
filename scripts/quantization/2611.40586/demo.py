#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.40586 — SelfQuant numerical diagnostic.

Audit 2026-12-02: 不一致. See README for formula corrections and
unimplemented paper steps. Qwen mode is not full paper reproduction.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def layer_kl(w, x, bits):
    dq, _, _ = qc.quant_rtn_group(w, bits=bits, group_size=64)
    return qc.kl_proxy(x @ w, x @ dq)


def greedy_alloc(layers, acts, budget_bytes):
    """从全 2bit 起步，按 KL-per-byte 收益贪心升级位宽，直至预算耗尽。"""
    alloc = [2] * len(layers)
    bytes_now = [(w.size * a + 7) // 8 for w, a in zip(layers, alloc)]
    used = sum(bytes_now)
    if used > budget_bytes:
        raise ValueError("infeasible byte budget")
    while True:
        best_gain, best_i = None, -1
        for i, (w, x, a) in enumerate(zip(layers, acts, alloc)):
            nxt = {2: 4, 4: 8, 8: None}[a]
            if nxt is None:
                continue
            extra = (w.size*nxt+7)//8 - (w.size*a+7)//8
            if used + extra > budget_bytes:
                continue
            gain = layer_kl(w, x, a) - layer_kl(w, x, nxt)  # KL 下降量
            score = gain / max(extra, 1)
            if score > 0 and (best_gain is None or score > best_gain):
                best_gain, best_i = score, i
        if best_i < 0:
            break
        old = alloc[best_i]
        used += (layers[best_i].size*{2: 4, 4: 8}[old]+7)//8 - (layers[best_i].size*old+7)//8
        alloc[best_i] = {2: 4, 4: 8}[old]
    return alloc, used


def total_kl(layers, acts, alloc):
    return float(np.mean([layer_kl(w, x, b) for w, x, b in zip(layers, acts, alloc)]))


def run_synthetic():
    rng = np.random.default_rng(8)
    layers = [qc.make_outlier_weights(48, 48, seed=i) for i in range(6)]
    acts = [qc.make_calib_acts(96, 48, seed=i) for i in range(6)]
    fp_bytes = sum(w.size * 2 for w in layers)
    budget = int(fp_bytes * 0.4)
    alloc, used = greedy_alloc(layers, acts, budget)
    # uniform 基线：能放进预算的最高统一位宽
    uniform = None
    for ub in (8, 4, 2):
        ub_bytes = sum((w.size * ub + 7) // 8 for w in layers)
        if ub_bytes <= budget:
            uniform = [ub] * len(layers)
            break
    kl_g = total_kl(layers, acts, alloc)
    kl_u = total_kl(layers, acts, uniform)
    print(f"budget={budget}B, greedy_alloc={alloc}, used={used}B")
    print(f"uniform_alloc={uniform}, kl_greedy={kl_g:.6f}, kl_uniform={kl_u:.6f}")
    return {"alloc": alloc, "kl_greedy": kl_g, "kl_uniform": kl_u}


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
