#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39003 — PTQ-NAS-Bench numerical diagnostic.

Audit 2026-12-02: 不一致. See README for formula corrections and
unimplemented paper steps. Qwen mode is not full paper reproduction.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def qnp_score(weights, quantized, mean_hessian_traces):
    """Paper Eq. 3: sum_l meanTrace(H_l) * ||Q(W_l)-W_l||_F^2.

    Requires externally measured loss-Hessian traces; output KL is not a substitute.
    """
    if not len(weights)==len(quantized)==len(mean_hessian_traces):
        raise ValueError("one Hessian trace required per layer")
    return float(sum(t*np.sum((q-w)**2) for w,q,t in zip(weights,quantized,mean_hessian_traces)))


def eval_config(w, x, bits, gs, sym):
    """返回 (输出 KL 代理, BitOps) 。BitOps ≈ d_in*d_out*w_bits*a_bits。"""
    dq, _, _ = qc.quant_rtn_group(w, bits=bits, group_size=gs, sym=sym)
    kl = qc.kl_proxy(x @ w, x @ dq)
    bitops = w.size * bits * 8  # 激活固定 8bit 代理
    return kl, bitops


def search_layers(layers, acts, bitops_budget):
    """在 BitOps 预算内逐层选配置（输出 KL 敏感度启发式，非论文 QNP）。"""
    grid = [(b, g, s) for b in (2, 4, 8) for g in (32, 64) for s in (False, True)]
    chosen = []
    remaining = bitops_budget
    for i, w in enumerate(layers):
        cands = []
        for b, g, s in grid:
            kl, bitops = eval_config(w, acts[i], b, g, s)
            cands.append((b, g, s, kl, bitops))
        # 敏感度=该层最佳/最差 KL 差距，越大越敏感，优先给高 bit
        sens = max(c[3] for c in cands) - min(c[3] for c in cands)
        chosen.append({"cands": cands, "sens": sens})
    order = np.argsort([-c["sens"] for c in chosen])
    picks = [None] * len(chosen)
    minimum = [min(v[4] for v in c["cands"]) for c in chosen]
    if sum(minimum) > bitops_budget:
        raise ValueError("infeasible BitOps budget")
    for position, i in enumerate(order):
        reserve = sum(minimum[j] for j in order[position+1:])
        fitted = [c for c in sorted(chosen[i]["cands"], key=lambda c: c[3]) if c[4] <= remaining-reserve]
        if fitted:
            pick = fitted[0]
        else:
            # 预算耗尽：回退到该层 BitOps 最低的配置，并如实记录超预算
            pick = min(chosen[i]["cands"], key=lambda c: c[4])
        picks[i] = (pick[0], pick[1], pick[2], pick[3], pick[4])
        remaining -= pick[4]
    return picks


def run_synthetic():
    rng = np.random.default_rng(1)
    layers = [qc.make_outlier_weights(64, 64, seed=i) for i in range(4)]
    acts = [qc.make_calib_acts(128, 64, seed=i) for i in range(4)]
    fp_bitops = sum(w.size * 16 * 8 for w in layers)
    budget = int(fp_bitops * 0.30)  # 30% BitOps 预算
    picks = search_layers(layers, acts, budget)
    for i, p in enumerate(picks):
        print(f"layer{i}: W{p[0]} g{p[1]} sym={p[2]} kl={p[3]:.6f} bitops={p[4]}")
    print(f"bitops_budget={budget}, used={sum(p[4] for p in picks)}")
    return {"picks": picks, "budget": budget}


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
