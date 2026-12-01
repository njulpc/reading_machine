#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39003 — PTQ-NAS-Bench 复现。

论文要点：把 PTQ 超参（位宽、group size、对称性）视为可搜索配置，
用量化噪声敏感度(QNP 式)打分并在 BitOps 算力预算约束下逐层选择配置，
形成可复现的 PTQ 配置搜索基准。

本 demo 在 synthetic 模式对 4 个带异常通道的合成层执行完整配置搜索。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def eval_config(w, x, bits, gs, sym):
    """返回 (输出 KL 代理, BitOps) 。BitOps ≈ d_in*d_out*w_bits*a_bits。"""
    dq, _, _ = qc.quant_rtn_group(w, bits=bits, group_size=gs, sym=sym)
    kl = qc.kl_proxy(x @ w, x @ dq)
    bitops = w.size * bits * 8  # 激活固定 8bit 代理
    return kl, bitops


def search_layers(layers, acts, bitops_budget):
    """在 BitOps 预算内逐层选配置（QNP 敏感度排序的贪心选择）。"""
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
    for i in order:
        fitted = [c for c in sorted(chosen[i]["cands"], key=lambda c: c[3]) if c[4] <= remaining]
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
    ok, payload = qc.try_load_qwen()
    if not ok:
        print("QWEN_BLOCKED:", payload)
        return {"qwen": "blocked"}
    mdl = payload["model"]
    import torch
    ws = [p.detach().float().cpu().numpy() for n, p in mdl.named_parameters() if p.dim() == 2][:2]
    acts = [qc.make_calib_acts(64, w.shape[0], seed=0) for w in ws]
    budget = int(sum(w.size * 16 * 8 for w in ws) * 0.3)
    picks = search_layers(ws, acts, budget)
    print("qwen picks:", [(p[0], p[1], p[2]) for p in picks])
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
