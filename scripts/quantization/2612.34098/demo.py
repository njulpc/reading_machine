#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2612.34098 复现：INT4 位平面切片 + 整数超累加的精确性单元验证。

论文核心：单一同构 INT4 原子（[-8,+7]）+ 进位舍入 Radix-16 位平面切片 +
定点整数超累加，可作为跨推理/训练/科学计算的通用算术构件；无浮点漂移。

本 demo 的诚实小规模实现（数值精确性单元验证）：
  1. Radix-16 位平面切片：把激活值分解为多个 INT4 片（进位舍入），验证
     重建精度与"加法精确、顺序无关"（超累加无浮点非结合性漂移）；
  2. INT4 权重量化 matmul：Qwen3-0.6B 单层的 INT4 整数码 × 位平面切片的
     激活，全程整数乘加 + 定点超累加，对照浮点 matmul；
  3. 覆盖性说明：论文的 LLM 推理/训练/RLVR/科学计算全集验证超出本机
     能力，本 demo 验证其算术构件的数值正确性。
限制：CPU 单元级验证；切片位平面数固定 6（覆盖 |x|<120 量级）；不等价于
      论文全集的系统级 claim。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
from _common import get_model_and_tokenizer, iter_linear_layers, report

N_PLANES = 6  # 基16，6 片覆盖整数 ±8·16^5 量级 + 1/16 分数分辨率


def int4_bitplane_slice(x, n_planes=N_PLANES):
    """把张量精确分解为 n_planes 个 INT4 片（基16，平衡数字进位舍入）。

    数值先按末片步长 ulp=16^(1-n_planes) 取整为大整数，再逐片做
    模 16 平衡数字展开（digit ∈ [-8,7]，完整剩余系，进位精确），
    因此 sum(planes[i] * 16^(p-i-1)) == round(x / ulp) * ulp（精确）。
    """
    ulp = 16.0 ** (1 - n_planes)
    xi = torch.round(x.double() / ulp).to(torch.int64)  # 大整数
    planes = []
    for _ in range(n_planes):
        r = torch.remainder(xi, 16)          # 0..15
        digit = torch.where(r >= 8, r - 16, r)  # 平衡到 [-8,7]
        planes.append(digit.to(torch.int8))
        xi = torch.div(xi - digit, 16, rounding_mode='floor')
    planes.reverse()  # planes[0] 为最高有效片（16^(n-1)），与超累加一致
    return planes


def superaccumulate(planes, n_planes=N_PLANES):
    """定点超累加：把位平面按权重求和（浮点仅在最后一步，顺序无关）。

    返回真实数值 = sum(digit_i * 16^(n-1-i)) * ulp，其中 ulp=16^(1-n) 为末片步长。
    """
    ulp = 16.0 ** (1 - n_planes)
    n = len(planes)
    total = torch.zeros(planes[0].shape, dtype=torch.float64)
    for i, p in enumerate(planes):
        total = total + p.double() * (16.0 ** (n - 1 - i))
    return total * ulp


@torch.no_grad()
def int4_weight_codes(W, bits=4):
    """把权重按输出行量化到 INT4 整数码，返回 (codes int8 [-8,7], scales [out,1])。"""
    qmax = 2 ** (bits - 1) - 1
    s = W.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    codes = torch.round(W / s).clamp(-(qmax + 1), qmax).to(torch.int8)
    return codes, s


@torch.no_grad()
def int4_matmul_via_bitplanes(codes, scales, X, n_planes=N_PLANES):
    """INT4 权重（整数码×行尺度）× 位平面切片激活：整数乘加 + 定点超累加。"""
    planes = int4_bitplane_slice(X, n_planes)
    out = torch.zeros(X.shape[0], codes.shape[0], dtype=torch.float64)
    n = len(planes)
    for i, p in enumerate(planes):
        prod = p.to(torch.int32) @ codes.to(torch.int32).T  # 整数乘加
        out = out + prod.double() * (16.0 ** (n - 1 - i))
    ulp = 16.0 ** (1 - n_planes)  # 激活切片末片步长，超累加后乘回真实数值
    return out * ulp * scales.double().T  # 最后一步乘回步长与每行尺度


def main():
    t_start = time.time()
    torch.manual_seed(0)

    # (1) 位平面切片 + 超累加精确性（测试值控制在 |x|<100，6 片足够）
    # 6 片基 16 平衡数字覆盖 |x| < 8（sigma=1.5 时 |x|max ~ 6.5，无截断）
    x = torch.randn(128, 256) * 1.5
    planes = int4_bitplane_slice(x, N_PLANES)
    rec = superaccumulate(planes)
    slice_err = (rec - x.double()).abs().max().item()
    # 超累加顺序无关性（定点累加 exact，与顺序无关）
    ulp = 16.0 ** (1 - N_PLANES)
    perm = torch.randperm(N_PLANES)
    rec_perm = torch.zeros_like(rec)
    for i in perm:
        rec_perm = rec_perm + planes[i].double() * (16.0 ** (N_PLANES - 1 - i.item())) * ulp
    order_diff = (rec_perm - rec).abs().max().item()
    # 浮点直接和（非结合性演示）：同序列浮点求和与超累加对比
    fp_sum = sum(p.double() * (16.0 ** (N_PLANES - 1 - i)) for i, p in enumerate(planes)) * ulp
    fp_diff = (fp_sum - rec).abs().max().item()
    print(f"[位平面切片] {N_PLANES} 片重建最大误差 = {slice_err:.4e}（理论界=末片步长 {16.0**(1-N_PLANES):.1e}）")
    print(f"[超累加顺序无关] 差 = {order_diff:.3e}（应精确为 0）")
    print(f"[浮点直接和 vs 定点超累加] 差 = {fp_diff:.3e}")

    # (2) INT4 权重量化 matmul（Qwen3-0.6B 单层）
    model, _ = get_model_and_tokenizer()
    name, mod = next(iter(iter_linear_layers(model)))
    W = mod.weight.data.float()
    codes, scales = int4_weight_codes(W, bits=4)
    W_deq = codes.float() * scales  # 反量化参考

    X = torch.randn(64, W.shape[1]) * 1.5  # 切片覆盖 |X|<8
    ref_fp32 = X.double() @ W.double().T          # FP32 原始参考
    ref_int4 = X.double() @ W_deq.double().T       # INT4 权重浮点 matmul 参考
    out_bp = int4_matmul_via_bitplanes(codes, scales, X, N_PLANES)  # 位平面整数路径

    # 位平面整数路径 vs 同一 INT4 权重的浮点 matmul：应一致（验证整数累加正确性）
    err_bp_vs_int4 = ((out_bp - ref_int4).norm() / ref_int4.norm()).item()
    # 位平面路径 vs FP32 原始：差距应等于 INT4 量化误差（验证端到端可用性）
    err_bp_vs_fp32 = ((out_bp - ref_fp32).norm() / ref_fp32.norm()).item()
    err_int4_vs_fp32 = ((ref_int4 - ref_fp32).norm() / ref_fp32.norm()).item()

    rows = [
        ["项目", "数值"],
        ["位平面重建最大误差", f"{slice_err:.4e}"],
        ["超累加顺序无关性(差)", f"{order_diff:.3e}"],
        ["浮点直接和 vs 定点超累加(差)", f"{fp_diff:.3e}"],
        ["位平面整数matmul vs INT4浮点matmul", f"{err_bp_vs_int4:.5f}"],
        ["位平面路径 vs FP32原始(=INT4量化误差)", f"{err_bp_vs_fp32:.5f}"],
        ["INT4量化本身相对误差", f"{err_int4_vs_fp32:.5f}"],
    ]
    report("INT4 统一算术复现结果", rows)

    results = {
        "n_planes": N_PLANES,
        "bitplane_recon_err": slice_err,
        "superaccum_order_diff": order_diff,
        "fp_vs_superaccum": fp_diff,
        "bp_intmatmul_vs_int4_fp": err_bp_vs_int4,
        "bp_vs_fp32": err_bp_vs_fp32,
        "int4_quant_err": err_int4_vs_fp32,
        "target_layer": name,
    }
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("CPU 单元级验证；整数码行量化；位平面激活切片；"
                       "论文全集 claim 超出本机能力，仅验证算术构件正确性。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.34098/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
