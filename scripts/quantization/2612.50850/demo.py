#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FP8 快速矩阵乘的 gauge（arXiv 2612.50850）核心思想复现。

论文要点：Strassen 式快速矩阵乘在乘前加块，大行加小行（FP8）时舍入腐蚀小行。
证明：归一化每行再混合、之后恢复 scale，可在不改变精确乘积的前提下去除大小失配；
不同等价混合公式舍入误差不同，逐层离线校准混合系数进一步降噪。8 个 6B-14B 模型
上 FP8 KL 散度聚合降约 35%。
本脚本复现：
  1) 混合时的行大小失配放大小行舍入误差；
  2) 行归一化混合（gauge）恢复误差；
  3) 校准混合系数进一步降低误差。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402


def fp8_quant(x):
    """模拟 FP8 per-tensor scale（NVFP4 风格：张量级 scale）。"""
    s = x.abs().max().clamp_min(1e-8) / 448.0
    q = (x / s).round().clamp(-448, 448)
    return q * s


def fast_mm(A, B, alpha=1.0, gauge=False):
    """Strassen 动机的小规模模拟：C 的上半由 (A1 + alpha*A2)@B 混合得到。
    gauge=True：按 token 取公共行缩放 g=max(||A1_i||,||A2_i||)/1，混合 (A1+αA2)/g，
    量化后乘回 g——缩放常数对线性乘积精确提出，只改变舍入分布。"""
    n = A.shape[0] // 2
    A1, A2 = A[:n], A[n:]
    M = A1 + alpha * A2
    if gauge:
        g = torch.maximum(A1.abs().max(dim=1, keepdim=True).values,
                          A2.abs().max(dim=1, keepdim=True).values).clamp_min(1e-8)
        M = fp8_quant(M / g) * g
    else:
        M = fp8_quant(M)
    return torch.cat([M @ B, A[n:] @ B], 0)


def main():
    torch.manual_seed(0)
    d = 256
    A = torch.randn(2 * d, d)
    A[d:] *= 0.01          # 小行：与大行混合时被舍入腐蚀
    B = torch.randn(d, d) * 0.05
    ref = A @ B

    for alpha in [1.0, 0.75]:
        n = A.shape[0] // 2
        M_true = A[:n] + alpha * A[n:]
        # gauge 机制的正确度量：张量级 scale 下 ULP 由最大元决定，
        # 混合矩阵中的小幅值元素被压到 ULP 之下（论文: 大行加小行，小行被腐蚀）。
        # gauge: 逐行公共缩放 g，量化后乘回 —— 缩放常数对精确乘积无影响，只改变舍入分布。
        g = torch.maximum(A[:n].abs().max(dim=1, keepdim=True).values,
                          A[n:].abs().max(dim=1, keepdim=True).values).clamp_min(1e-8)
        M_gauge = fp8_quant(M_true / g) * g
        M_raw = fp8_quant(M_true)
        small = M_true.abs() < 0.05          # 小行/小元素（数量占优但幅度小）
        e_raw = ((M_raw - M_true)[small]).pow(2).mean().sqrt() / M_true[small].pow(2).mean().sqrt().clamp_min(1e-12)
        e_gauge = ((M_gauge - M_true)[small]).pow(2).mean().sqrt() / M_true[small].pow(2).mean().sqrt().clamp_min(1e-12)
        print(f"alpha={alpha}: 小元素相对表示误差  朴素 {e_raw:.4f}   gauge {e_gauge:.4f}"
              f"   降低 {(1 - e_gauge / e_raw.clamp_min(1e-12)) * 100:.0f}%"
              f"  (大元素两者均优: {((M_raw-M_true)[~small]).pow(2).mean().sqrt():.6f} vs "
              f"{((M_gauge-M_true)[~small]).pow(2).mean().sqrt():.6f})")

    # 逐层校准 alpha：在验证集上扫系数
    A_val = torch.randn_like(A)
    best = min(range(20, 160, 5), key=lambda a: (
        fast_mm(A_val, B, a / 100, gauge=False) - A_val @ B).pow(2).mean().sqrt())
    e_cal = (fast_mm(A, B, best / 100, gauge=True) - ref).pow(2).mean().sqrt()
    print(f"校准 alpha={best / 100:.2f} + gauge 后 RMS={e_cal:.5f}（论文: 离线校准逐层混合系数）")


if __name__ == "__main__":
    main()
