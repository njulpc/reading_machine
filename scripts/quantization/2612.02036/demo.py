#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.02036 — SealKV: Accurate Low-Bit KV Compression for Faster LLM Inference.

数值诊断复现：密封块思想对应的「per-channel 共享偏移减法」+ Hadamard 旋转
+ 低 bit RTN 的组合（论文核心可迁移观察：偏移减法使现有量化器最多 +32 分）。
synthetic 验证偏移减法对 KV 类张量的误差削减；qwen 模式在真实 cache.update
写入处（RoPE 之后）注入 offset+RHT+RTN。非完整论文复现（无 trellis 编码、
无融合 kernel、无 vLLM 集成）。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def make_kv_like(n=256, d=128, seed=0, offset_gain=6.0):
    """构造含共享 per-channel 偏移与通道离群的 KV 类张量。"""
    rng = np.random.default_rng(seed)
    offset = rng.standard_normal(d) * offset_gain  # 邻近 token 共享的通道偏移
    x = rng.standard_normal((n, d)) * 0.6 + offset[None, :]
    return x, offset


def run_synthetic():
    x, offset = make_kv_like()
    rows = []
    for bits in (2, 3, 4):
        # (a) 原始 RTN
        dq_raw, _, _ = qc.quant_rtn_group(x, bits, 64)
        e_raw = qc.rel_err(x, dq_raw)
        # (b) 仅 Hadamard 旋转 + RTN（QuaRot 风格）
        rot = qc.apply_hadamard(x)
        dq_rot, _, _ = qc.quant_rtn_group(rot, bits, 64)
        e_rot = qc.rel_err(x, qc.apply_hadamard(dq_rot))  # 归一化变换自逆
        # (c) SealKV 风格：偏移减法 + 旋转 + RTN
        dq_seal = qc.subtract_offset_quant(x, bits, 64, rotate=True)
        e_seal = qc.rel_err(x, dq_seal)
        rows.append((bits, e_raw, e_rot, e_seal))
        print(f"bits={bits}: raw_rtn={e_raw:.5f}, rht_rtn={e_rot:.5f}, offset+rht+rtn={e_seal:.5f}")
    gains = [(b, (e_raw - e_seal) / max(e_raw, 1e-12)) for b, e_raw, _, e_seal in rows]
    print(f"offset_subtraction_error_reduction: " + ", ".join(f"{b}bit={g:.1%}" for b, g in gains))
    print(f"theoretical_memory_ratio_vs_bf16: 2bit=8.0x, 3bit=5.33x, 4bit=4.0x "
          f"(论文实测 2bit 6.6x 含 scale 开销)")
    return {"rows": rows, "gains": gains}


def run_qwen():
    def cache_quant(a):
        return qc.subtract_offset_quant(a, bits=2, group_size=64, rotate=True)
    return qc.run_generic_validation(
        Path(__file__).parent.name, cache_quant=cache_quant,
        scope=("SealKV-style KV cache interception: per-channel offset subtraction + "
               "Hadamard rotation + 2bit RTN at cache.update (post-RoPE). No trellis "
               "coding, no fused kernel; weights unchanged. Diagnostic port only."))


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
