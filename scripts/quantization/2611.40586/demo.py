#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.40586 — SelfQuant 复现。

论文要点：模型自身生成混合精度搜索信号——以固定 byte 预算为硬约束，
用量化前后输出的 KL 散度作为层敏感度代理，贪心地在各层间分配
{2,4,8} bit 位宽，无需人工指定的混合精度方案。

本 demo 在 6 层合成权重上执行 byte-budget 贪心位宽分配。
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
    bytes_now = [w.size * a // 8 for w, a in zip(layers, alloc)]
    used = sum(bytes_now)
    while True:
        best_gain, best_i = None, -1
        for i, (w, x, a) in enumerate(zip(layers, acts, alloc)):
            nxt = {2: 4, 4: 8, 8: None}[a]
            if nxt is None:
                continue
            extra = w.size * (nxt - a) // 8
            if used + extra > budget_bytes:
                continue
            gain = layer_kl(w, x, a) - layer_kl(w, x, nxt)  # KL 下降量
            score = gain / max(extra, 1)
            if best_gain is None or score > best_gain:
                best_gain, best_i = score, i
        if best_i < 0:
            break
        old = alloc[best_i]
        used += layers[best_i].size * ({2: 4, 4: 8}[old] - old) // 8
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
        ub_bytes = sum(w.size * ub // 8 for w in layers)
        if ub_bytes <= budget:
            uniform = [ub] * len(layers)
            break
    kl_g = total_kl(layers, acts, alloc)
    kl_u = total_kl(layers, acts, uniform)
    print(f"budget={budget}B, greedy_alloc={alloc}, used={used}B")
    print(f"uniform_alloc={uniform}, kl_greedy={kl_g:.6f}, kl_uniform={kl_u:.6f}")
    return {"alloc": alloc, "kl_greedy": kl_g, "kl_uniform": kl_u}


def run_qwen():
    ok, payload = qc.try_load_qwen()
    if not ok:
        print("QWEN_BLOCKED:", payload)
        return {"qwen": "blocked"}
    mdl = payload["model"]
    import torch
    ws = [p.detach().float().cpu().numpy() for n, p in mdl.named_parameters() if p.dim() == 2][:3]
    acts = [qc.make_calib_acts(32, w.shape[0], seed=i) for i, w in enumerate(ws)]
    budget = int(sum(w.size * 2 for w in ws) * 0.4)
    alloc, used = greedy_alloc(ws, acts, budget)
    print(f"qwen greedy_alloc={alloc}, budget={budget}B used={used}B")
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
