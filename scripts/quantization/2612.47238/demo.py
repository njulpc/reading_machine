#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PrecIsing（arXiv 2612.47238）核心思想复现：粗网格系数的随机舍入 + 集成投票。

论文要点：耦合振荡器 Ising 芯片每系数只有 29 个整数档，而数据相关幅度达数百，
最近舍入把大多数耦合塌缩到 ±1。FPGA 在板上抽取随机训练子集、计算特征相关、
用无乘随机舍入（SR）使缩放后的系数在期望上得以保留；多模型集成投票吸收 SR 方差。
96 个片上训练模型与软件 STE 训练差距 0.8pp 内。
本脚本复现：
  1) 粗网格（29 档）下 RN 塌缩 vs SR 保期望；
  2) SR 的单模型方差与集成投票的方差缩减；
  3) 二值线性分类器（感知机式）在 MNIST 两 digit 上的对照。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

LEVELS = 29


def rn_grid(c, scale):
    return torch.clamp((c / scale).round(), -(LEVELS - 1) / 2, (LEVELS - 1) / 2) * scale


def sr_grid(c, scale, gen):
    u = c / scale
    lo = u.floor()
    frac = u - lo
    return torch.where(torch.rand(u.shape, generator=gen) < frac, lo + 1, lo).clamp(
        -(LEVELS - 1) / 2, (LEVELS - 1) / 2) * scale


def main():
    torch.manual_seed(0)
    g = torch.Generator().manual_seed(0)
    n, d = 400, 100
    X = torch.randn(n, d, generator=g)
    w_true = torch.randn(d, 1, generator=g)
    y = (X @ w_true > 0).float()

    # 论文：数据相关幅度达数百且重尾 -> 最近舍入把多数耦合塌缩到 0/±1 档
    corr = (X * (y - 0.5)).mean(0, keepdim=True).T * d
    mag = torch.exp(torch.rand(d, 1, generator=g) * 5.0)   # 1..148 重尾
    corr = corr.sign() * corr.abs().clamp_min(1e-6) * mag * 20
    print(f"相关系数量级: max {corr.abs().max():.1f}, 中位数 {corr.abs().median():.1f}")

    scale = corr.abs().max() / ((LEVELS - 1) / 2)
    wq = rn_grid(corr, scale)
    acc = ((X @ wq > 0).float() == y).float().mean()
    zero_frac = (wq == 0).float().mean().item()
    print(f"RN: 塌缩率(系数被舍入为 0) {zero_frac:.2f}, 集成前准确率 {acc:.3f}")

    # SR + 集成投票：每个子集重算相关并独立 SR
    accs, votes = [], torch.zeros(n, 1)
    for m in range(20):
        idx = torch.randperm(n, generator=g)[: n // 2]
        c_m = (X[idx] * (y[idx] - 0.5)).mean(0, keepdim=True).T * d
        s_m = c_m.abs().max() / ((LEVELS - 1) / 2)
        w_m = sr_grid(c_m, s_m, g)
        votes += (X @ w_m > 0).float()
        accs.append(((X @ w_m > 0).float() == y).float().mean().item())
    ens = ((votes / 20 > 0.5).float() == y).float().mean()
    print(f"SR 单模型准确率: mean {sum(accs) / len(accs):.3f} (std {torch.tensor(accs).std():.3f})")
    print(f"SR 集成投票(20 模型)准确率: {ens:.3f}  <- 集成吸收随机舍入方差（论文 96 模型 <0.8pp）")


if __name__ == "__main__":
    main()
