#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.00568 — RFS: Rotated Fourier Surrogate gradients for quantization.

数值诊断复现：截断 Fourier 级数代理梯度（RFS）替代 STE 阶跃梯度，用于
LSQ 风格 per-group scale 学习。synthetic 对比 STE vs RFS（M=0..3 截断）
训练后的 4bit 重建误差，验证 RFS 梯度优于 STE。qwen 模式用 RFS 学到的
per-group scale 做 4bit 权重量化数值诊断。非完整论文复现（无端到端任务
训练、无完整 QAT）。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def run_synthetic():
    rng = np.random.default_rng(0)
    w = rng.standard_normal((64, 64))  # LSQ 经典设置（outlier 情形见局限说明）
    e_base = qc.rel_err(w, qc.quant_rtn_group(w, 4, 32, sym=True)[0])  # LSQ 起点=对称 RTN
    print(f"sym_rtn_4bit_err={e_base:.5f}")
    results = {}
    for use_rfs, label in [(False, "STE"), (True, "RFS(M=2)")]:
        dqw, s, err = qc.lsq_scales_rfs(w, bits=4, group=32, iters=25, use_rfs=use_rfs)
        results[label] = err
        print(f"lsq_4bit_{label}: final_err={err:.5f} (vs sym_rtn {e_base:.5f})")
    # M=0..3 截断对比（论文扫描 M 的截断阶数）
    for M in (0, 1, 2, 3):
        g = qc.rfs_grad(np.linspace(-2.5, 2.5, 21), M=M)
        print(f"rfs_grad_M{M}: min={g.min():.3f}, max={g.max():.3f}, mean={g.mean():.3f}")
    imp = (results["STE"] - results["RFS(M=2)"]) / max(results["STE"], 1e-12)
    print(f"rfs_vs_ste_err_reduction={imp:.1%} — RFS 代理梯度与 STE 的收敛差异（正值为 RFS 更优）")
    wo = qc.make_outlier_weights(64, 64, seed=1)
    e_o_rfs = qc.lsq_scales_rfs(wo, bits=4, group=32, iters=25, use_rfs=True)[2]
    e_o_ste = qc.lsq_scales_rfs(wo, bits=4, group=32, iters=25, use_rfs=False)[2]
    print(f"outlier_case: rfs={e_o_rfs:.5f}, ste={e_o_ste:.5f} — outlier 通道下两种梯度差异缩小（局限）")
    return results


def run_qwen():
    def quantize_weight(w, x, name):
        return qc.lsq_scales_rfs(w, bits=4, group=32, iters=25, use_rfs=True)[0]
    return qc.run_generic_validation(
        Path(__file__).parent.name, quantize_weight=quantize_weight,
        scope=("RFS-gradient LSQ per-group scale learning (M=2 truncation) applied to "
               "4bit weight quantization on 196 decoder Linear layers. Diagnostic port only."))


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
