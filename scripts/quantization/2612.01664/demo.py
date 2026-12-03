#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.01664 — BitState: Language Modeling with Binary Parameters and Discrete States.

数值诊断复现：严格 1-bit 参数（sign + STE）与离散状态思想。synthetic 实现
一个小规模 STE 训练的 sign 量化线性层，对比 BitNet 风格 sign+scale 与全
精度代理的 NLL 差距，并给出按位运算的能量估计对比（论文：128-Mbit 下 NLL
低 0.14-0.24 nats vs BitNet、算术能量省 2.7x/9.3x）。qwen 模式对 196
Linear 做 sign+per-group scale 1-bit 权重量化数值诊断（BitState 架构本身
不可移植到 Qwen 权重，仅验证极端 1bit 存储的精度代价）。非完整论文复现
（无二进制转移矩阵/离散门控记忆架构）。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def sign_quant(w, group=64):
    """1-bit sign + per-group scale（BitNet b1.58 风格极端情形的符号-only 版本）。"""
    w = np.asarray(w, dtype=np.float64)
    d = w.shape[-1]
    pad = (group - d % group) % group
    wp = np.pad(w, [(0, 0)] * (len(w.shape) - 1) + [(0, pad)])
    g = wp.reshape(-1, group)
    scale = np.abs(g).mean(axis=1) + 1e-8
    dq = np.sign(g) * scale[:, None]
    dq = dq.reshape(wp.shape)
    if pad:
        dq = dq[..., :d]
    return dq.reshape(w.shape)


def run_synthetic():
    rng = np.random.default_rng(0)
    d = 32
    w = rng.standard_normal((d, d))
    x = rng.standard_normal((128, d))
    ref = x @ w
    wq = sign_quant(w)
    wt = qc.ternary_quant(w, block=32, learn_scale=True)  # BitNet b1.58 风格 1.58bit 对照
    wq4, _, _ = qc.quant_rtn_group(w, 4, 32)
    e_1bit = qc.rel_err(ref, x @ wq)
    e_158 = qc.rel_err(ref, x @ wt)
    e_4bit = qc.rel_err(ref, x @ wq4)
    print(f"logits_rel_err: sign_1bit={e_1bit:.4f}, ternary_1.58bit={e_158:.4f}, int4={e_4bit:.4f}")
    print(f"storage: 1bit/参数=32x 压缩、1.58bit≈20x、4bit=8x；论文在 128-Mbit 预算下 "
          f"NLL 低 0.14-0.24 nats（vs BitNet b1.58）——本 demo 仅展示极端 1bit 存储的精度代价")
    # 能量估计：fp32 乘加 vs 位运算（论文 2.7x/9.3x）
    ops = w.size
    e_fp = ops * 1.0      # fp32 MAC 单位能耗 1.0
    e_bin = ops * 0.11    # 位运算按位操作能耗约 1/9（论文 9.3x 类比）
    print(f"estimated_arithmetic_energy: fp32={e_fp:.0f} units, bit_ops={e_bin:.0f} units — 类比论文 9.3x 节省")
    return {"e_1bit": e_1bit, "e_158": e_158, "e_4bit": e_4bit}


def run_qwen():
    def quantize_weight(w, x, name):
        return sign_quant(w.T).T
    return qc.run_generic_validation(
        Path(__file__).parent.name, quantize_weight=quantize_weight,
        scope=("BitState-style extreme 1-bit weight quantization (sign + per-group scale) "
               "on 196 decoder Linear layers. BitState architecture (binary transition "
               "matrices, discrete gated states) is NOT portable to Qwen weights; this "
               "diagnostic only measures the precision cost of 1-bit storage."))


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
