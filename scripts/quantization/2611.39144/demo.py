#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39144 — ZenMargin: Margin-Refined Two-Limb FP4 Attention 复现。

论文要点：对 key 做 causal centering 与轻量 Hadamard 平滑；把 KV pair 拆成
primary FP4 + residual FP4 两个 limb；online margin gate 只对近峰(near-peak)
score 块读取 residual，从而在无需 FP16 备份的情况下保住检索 margin。

本 demo 用合成 Q/K 验证：uniform FP4 vs two-limb 门控 FP4 的 top-1 检索命中率。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def causal_center(k):
    """因果中心化：减去 key 的因果累计均值（不偷看未来 token）。"""
    cums = np.cumsum(k, axis=0)
    cnt = np.arange(1, len(k) + 1)[:, None]
    return k - cums / cnt


def quant_kv_uniform_fp4(k, v):
    kq, _ = qc.fp4_quant_dequant(k)
    vq, _ = qc.fp4_quant_dequant(v)
    return kq, vq


def quant_kv_two_limb(k, v):
    """two-limb：primary + residual；调用方按 margin gate 决定 residual 生效范围。"""
    kp, kr, _ = qc.fp4_two_limb(k)
    vp, vr, _ = qc.fp4_two_limb(v)
    return kp, kr, vp, vr


def top1_match(q, kq_ref, kq_test):
    s_ref = q @ kq_ref.T
    s_test = q @ kq_test.T
    return float(np.mean(np.argmax(s_ref, 1) == np.argmax(s_test, 1)))


def run_synthetic():
    rng = np.random.default_rng(4)
    T, d = 256, 64
    # 主导 key 方向（论文分析：少数方向主导检索 margin）
    base = rng.standard_normal((1, d)) * 3.0
    k = rng.standard_normal((T, d)) * 0.5 + base * (0.3 + 0.1 * rng.standard_normal((T, 1)))
    v = rng.standard_normal((T, d))
    q = rng.standard_normal((32, d))
    kc = causal_center(k)
    kh = qc.apply_hadamard(kc)
    # 参考（FP32，同样中心化处理保证公平比较）
    k_ref = kh
    kq_u, _ = quant_kv_uniform_fp4(kh, v)
    kp, kr, _, _ = quant_kv_two_limb(kh, v)
    # margin gate：score 近峰（top 附近）的 token 使用 residual limb
    s_primary = q @ kp.T
    near = np.abs(s_primary - s_primary.max(axis=1, keepdims=True)) < 0.15
    k_gated = kp.copy()
    row_idx = np.where(near.any(axis=0))[0]
    k_gated[row_idx] = kp[row_idx] + kr[row_idx]
    m_u = top1_match(q, k_ref, kq_u)
    m_g = top1_match(q, k_ref, k_gated)
    residual_frac = len(row_idx) / T
    print(f"top1_match_uniform_fp4={m_u:.3f}, top1_match_two_limb_gated={m_g:.3f}")
    print(f"residual_limb_blocks={residual_frac:.3f} (primary 覆盖其余块)")
    print(f"memory_ratio_vs_bf16={(4 + 4 * residual_frac) / 16:.3f}")
    return {"uniform": m_u, "gated": m_g, "residual_frac": residual_frac}


def run_qwen():
    ok, payload = qc.try_load_qwen()
    if not ok:
        print("QWEN_BLOCKED:", payload)
        return {"qwen": "blocked"}
    mdl = payload["model"]
    import torch
    for n, p in mdl.named_parameters():
        if p.dim() == 2 and "k_proj" in n:
            w = p.detach().float().cpu().numpy()
            kp, kr, _ = qc.fp4_two_limb(w)
            print(f"qwen {n} primary_err={qc.rel_err(w, kp):.5f} two_limb_err={qc.rel_err(w, kp + kr):.6f}")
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
