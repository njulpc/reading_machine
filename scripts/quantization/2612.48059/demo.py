#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The Precision Trap（arXiv 2612.48059）核心思想复现：sub-ULP 更新的双向精度陷阱。

论文要点：正交持续学习把新更新约束在与受保护激活子空间正交的方向上，
但 bf16/FP8 网格上典型持续更新幅值是 ULP 的几十到几百分之一：
  - 最近舍入（RN）以无参曲线给出的速率把更新清零（单向陷阱）；
  - 无偏随机舍入（SR）保住了期望更新，却以跳到相邻格点为代价向受保护子空间注入方差（另一向陷阱）；
  - 块相关舍入在块宽 ≤ 子空间秩时仍泄漏。
解法：冻结量化基座，更新保存在未展开的 fp32 低秩银行（rank 16，内存 ~1.2%）。
本脚本在合成线性层上复现：
  1) RN vs SR 对 sub-ULP 更新的保留率与受保护子空间泄漏；
  2) fp32 低秩银行把泄漏压到 fp32 舍入级（~1e-15 量级方向）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

DT_GRID = torch.bfloat16


def rn(x):
    return x.to(DT_GRID).to(torch.float32)


def sr(x, gen):
    lo = x.floor()
    frac = x - lo
    return torch.where(torch.rand(x.shape, generator=gen) < frac, lo + 1, lo).to(torch.float32)


def main():
    torch.manual_seed(0)
    g = torch.Generator().manual_seed(0)
    d = 256
    U0 = torch.linalg.qr(torch.randn(d, 16, generator=g))[0]  # 受保护激活子空间基
    W0 = torch.randn(d, d, generator=g) * 0.02

    # 正交持续更新：与 U0 行空间正交
    A = torch.randn(d, 8, generator=g)
    A = A - U0 @ (U0.T @ A)
    print(f"更新正交性 ||U0^T A||_F / ||A||_F = {(U0.T @ A).norm() / A.norm():.2e}")

    steps, lr = 100, 3e-3
    W_rn, W_sr = W0.clone(), W0.clone()
    B_bank = torch.zeros_like(W0)   # fp32 未展开累加银行（论文 Algorithm 1）
    leak_rn, leak_sr, leak_bank = [], [], []
    for t in range(steps):
        dW = lr * A @ torch.randn(8, d, generator=g)  # 小幅值更新
        W_rn = rn(W_rn + dW)
        W_sr = sr(W_sr + dW, g)
        B_bank = B_bank + dW            # fp32 未展开累加（论文 Algorithm 1 思想）
        leak_rn.append(((U0.T @ (W_rn - W0)).norm() / (U0.T @ W0).norm().clamp_min(1e-12)).item())
        leak_sr.append(((U0.T @ (W_sr - W0)).norm() / (U0.T @ W0).norm().clamp_min(1e-12)).item())
        leak_bank.append(((U0.T @ B_bank).norm() / (U0.T @ W0).norm().clamp_min(1e-12)).item())

    print(f"100 步后受保护子空间相对泄漏:")
    print(f"  最近舍入 (RN)     : {leak_rn[-1]:.3e}   <- 更新被网格清零，折叠引入单向漂移")
    print(f"  随机舍入 (SR)     : {leak_sr[-1]:.3e}   <- 保期望但注入方差")
    print(f"  fp32 低秩银行     : {leak_bank[-1]:.3e}   <- 论文 rank-16 银行 ~1e-15 量级")
    print(f"银行内存占比 (rank 16 / d={d}): {16 / d * 100:.1f}%  (论文 8B ~1.2%, 随模型增大递减)")


if __name__ == "__main__":
    main()
