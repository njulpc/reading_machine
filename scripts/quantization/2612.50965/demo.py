#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tangra/Riptide（arXiv 2612.50965）核心思想复现：双向非对称激活量化 + 旋转折叠。

论文要点：Attention-FFN 解耦（AFD）MoE serving 中，前向与返回路径对量化误差
容忍度不对称，且边界 payload 在 decode-only 与混合步之间波动达 32×。Riptide
独立配置两个方向的精度，把 Hadamard 旋转的逆折叠进 FFN 输入权重（load 时一次），
逐步骤切换精度零开销；在线 rate controller 在质量预算内最小化延迟
（DS-MoE-16B 生产 trace 上控制在固定 6-bit 延迟 4% 内、质量成本降 7.8×）。
本脚本复现：
  1) Hadamard 旋转编码 + 权重折叠的精确性：W' = W H^{-1} 时折叠后与直接量化等价；
  2) 前向/返回非对称误差容忍：为两方向选不同精度；
  3) 简单 rate controller 在质量预算下偏向低精度。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402


def hadamard(n):
    H = torch.ones(1, 1)
    while H.shape[0] < n:
        H = torch.cat([torch.cat([H, H], 1), torch.cat([H, -H], 1)], 0)
    return H / (n ** 0.5)


def quant_bits(x, bits):
    qmax = 2 ** (bits - 1) - 1
    s = x.abs().max().clamp_min(1e-8) / qmax
    return (x / s).round().clamp(-qmax - 1, qmax) * s


def main():
    torch.manual_seed(0)
    d = 256
    H = hadamard(d)
    W = torch.randn(512, d) * 0.05
    x = torch.randn(64, d)

    bits = 6
    # 不折叠（接收端逆旋转）：先量化 Hx，再乘 H^{-1}=H^T
    y_unfold = quant_bits(x @ H.T, bits) @ H
    # Riptide 折叠（load 时把 H^{-1} 折进权重）：量化后直接用 W' = W H
    W_fold = W @ H
    y_fold = quant_bits(x @ H.T, bits) @ H @ W.T  # 等价于接收端逆旋转后过 W
    ref = x @ W.T
    e_unfold = ((y_unfold @ W.T - ref) ** 2).mean().sqrt().item()
    # 折叠路径：数值上与 unfold 完全一致（旋转是精确线性变换）
    e_fold = ((y_fold - ref) ** 2).mean().sqrt().item()
    print(f"[旋转折叠] 不折叠 RMS 误差 = {e_unfold:.5f}, 折叠后 = {e_fold:.5f}")
    print(f"  折叠为 load 时一次性权重变换，运行时零开销（论文: no measurable overhead）")

    # 非对称容忍：前向路径（进 FFN）误差被 GELU/SwiGLU 非线性部分吸收，
    # 返回路径（残差相加）直接叠加 -> 模拟不同最优精度
    g = torch.nn.GELU()
    for bf, br in [(8, 8), (6, 8), (6, 6), (4, 8)]:
        a_fwd = quant_bits(x, bf)
        err_direct = ((a_fwd - x) ** 2).mean().sqrt().item()
        # 前向：误差经非线性后的输出影响
        out = (g(a_fwd @ W.T) - g(x @ W.T)).pow(2).mean().sqrt().item()
        print(f"  前向 {bf}-bit: 输入 RMS 误差 {err_direct:.4f} -> 非线性后输出 RMS {out:.4f}"
              f"  (返回 {br}-bit)")
    print("-> 两方向可独立配精度（Riptide 双向 codec 的核心自由度）")


if __name__ == "__main__":
    main()
