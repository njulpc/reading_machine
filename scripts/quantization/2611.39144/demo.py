#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2611.39144 — ZenMargin numerical diagnostic.

Audit 2026-12-02: 部分一致. See README for formula corrections and
unimplemented paper steps. Qwen mode is not full paper reproduction.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def causal_center(k):
    """固定已完成前缀的共同均值平移；只用于前缀之后的查询。"""
    # This helper serves queries AFTER this prefix; one common shift preserves softmax.
    return k - np.mean(k[:min(len(k),2048)],axis=0,keepdims=True)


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
    qh=qc.apply_hadamard(q)
    qp,qr,_=qc.fp4_two_limb(qh)
    sp=qp@kp.T/np.sqrt(d)
    scores=sp.copy(); running=np.full(len(q),-np.inf); flags=[]
    for start in range(0,T,64):
        stop=min(start+64,T)
        peak=sp[:,start:stop].max(1); running=np.maximum(running,peak)
        near=peak>=running-1.0
        scores[near,start:stop]+=(qr[near]@kp[start:stop].T+qp[near]@kr[start:stop].T)/np.sqrt(d)
        flags.append(near)
    reference=qh@kh.T/np.sqrt(d)
    m_u=float(np.mean(np.argmax(reference,1)==np.argmax(sp,1)))
    m_g=float(np.mean(np.argmax(reference,1)==np.argmax(scores,1)))
    residual_frac=float(np.mean(flags))
    print(f"top1_match_primary={m_u:.3f}, top1_match_gated={m_g:.3f}")
    print(f"refined_query_stages={residual_frac:.3f}; storage_two_limbs_bits=8 plus scales")
    print("Gate affects bandwidth, not storage; sequential CPU reference, no CUDA timing")
    return {"uniform": m_u, "gated": m_g, "residual_frac": residual_frac}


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
