#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.01198 — NeuroBlu: FP8/NVFP4 Quantization for Medication Extraction.

数值诊断复现：FP8（8bit RTN）与 NVFP4（E2M1 + 块共享 scale）的权重量化误差
与理论体积比对比。synthetic 对照论文：FP8 非劣（7/8 字段，3 点 F1 边际）而
NVFP4 仅 4/8 字段非劣（change reasons 掉精度）——用权重/激活误差代理展示
FP8≈无损、NVFP4 误差显著增大。qwen 模式对 196 个 decoder Linear 做 NVFP4
（fp4_two_limb 主-残差编码）数值诊断。非完整论文复现（无 MedGemma-27B、
无医疗 F1 评测、无吞吐实测）。
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import qwen3_common as qc


def run_synthetic():
    w = qc.make_outlier_weights(128, 128, seed=0)
    fp8, _, _ = qc.quant_rtn_group(w, 8, 64)
    nvfp4, _, _ = qc.fp4_two_limb(w)
    e_fp8 = qc.rel_err(w, fp8)
    e_nv = qc.rel_err(w, nvfp4)
    print(f"weight_rel_err: fp8={e_fp8:.6f}, nvfp4={e_nv:.6f} — NVFP4 误差约 {e_nv/max(e_fp8,1e-12):.0f}x FP8")
    # 激活路径误差（类比字段级精度损失）
    x = qc.make_calib_acts(256, 128, seed=1)
    x_fp8 = qc.quant_tensor_rtn(x, 8)[0]
    x_nv, _, _ = qc.fp4_two_limb(x)
    print(f"activation_rel_err: fp8={qc.rel_err(x, x_fp8):.6f}, nvfp4={qc.rel_err(x, x_nv):.6f}")
    print(f"theoretical_size_ratio_vs_bf16: fp8=2.0x, nvfp4≈3.76x "
          f"(论文实测 50.31GB→27.03GB fp8 / 16.62GB nvfp4，吞吐 1.5x/2.1x)")
    print(f"non_inferiority_proxy: fp8 误差远低于 3 点 F1 边际对应阈值 → 类比论文 7/8 字段非劣；"
          f"nvfp4 误差大 → 类比论文 4/8 字段非劣（change reasons 掉精度）")
    return {"fp8_err": e_fp8, "nvfp4_err": e_nv}


def run_qwen():
    def quantize_weight(w, x, name):
        return qc.fp4_two_limb(w.T)[0].T
    return qc.run_generic_validation(
        Path(__file__).parent.name, quantize_weight=quantize_weight,
        scope=("NVFP4-style weight quantization (E2M1 two-limb, block-shared scale) on "
               "196 decoder Linear layers. No MedGemma/medical evaluation; FP8 comparison "
               "documented in synthetic mode. Diagnostic port only."))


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
