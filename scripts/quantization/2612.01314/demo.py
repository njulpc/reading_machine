#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.01314 — TriSpark: Sparse Ternary Spiking Transformer on Edge FPGAs.

数值诊断复现：Q/K/V 三值化（{-1,0,+1} × 块级可学习缩放）+ RIA 引导 8:16
半结构化剪枝。synthetic 验证论文两点：(1) 可学习块缩放比固定 scale 误差更小
（论文 +0.46% 精度类比）；(2) 8:16 剪枝 50% 稀疏后误差可控（论文 DDR
18.97→11.94MB、cycle 3.31M→2.52M、单图能量 -25% 类比）。qwen 模式对 196
Linear 做 8:16 掩码+三值化数值诊断。非完整论文复现（无脉冲神经元、无
事件驱动硬件、无 FPGA RTL）。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def _ternary_fixed_scale(w, block=32):
    """启发式固定 scale（0.5×块内 max）——对应论文未引入可学习缩放前的基线。"""
    w = np.asarray(w, dtype=np.float64)
    d = w.shape[-1]
    pad = (block - d % block) % block
    wp = np.pad(w, [(0, 0)] * (len(w.shape) - 1) + [(0, pad)])
    g = wp.reshape(-1, block)
    alpha = np.abs(g).max(axis=1) * 0.5 + 1e-8
    dq = (np.sign(g) * alpha[:, None]).reshape(wp.shape)
    if pad:
        dq = dq[..., :d]
    return dq.reshape(w.shape)


def run_synthetic():
    w = qc.make_outlier_weights(64, 128, seed=0)
    e_fixed = qc.rel_err(w, _ternary_fixed_scale(w, block=32))
    e_learn = qc.rel_err(w, qc.ternary_quant(w, block=32, learn_scale=True, iters=30))
    print(f"ternary_err: fixed_scale={e_fixed:.5f}, learnable_block_scale={e_learn:.5f} "
          f"(可学习缩放误差 -{(e_fixed-e_learn)/e_fixed:.1%}，类比论文 +0.46% 精度)")
    wm = qc.mask_8_to_16(w, block=16, keep=8)
    sparsity = (wm == 0).mean()
    e_mask_tern = qc.rel_err(w, qc.ternary_quant(wm, block=32, learn_scale=True))
    print(f"8to16_mask: sparsity={sparsity:.1%} (论文目标 50%)，掩码后三值误差={e_mask_tern:.5f}")
    print(f"memory_proxy: 8:16 半结构化稀疏使存储约减半（论文 DDR 18.97→11.94MB），"
          f"三值符号 {-1,0,+1} 使乘法退化为加减（事件驱动硬件优势）")
    return {"e_fixed": e_fixed, "e_learn": e_learn, "sparsity": sparsity}


def run_qwen():
    def quantize_weight(w, x, name):
        wm = qc.mask_8_to_16(w, block=16, keep=8)
        return qc.ternary_quant(wm, block=32, learn_scale=True, iters=30)
    return qc.run_generic_validation(
        Path(__file__).parent.name, quantize_weight=quantize_weight,
        scope=("TriSpark-style 8:16 semi-structured pruning + ternary quantization with "
               "learnable block scales on 196 decoder Linear layers. No spiking neurons "
               "or event-driven hardware. Diagnostic port only."))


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
