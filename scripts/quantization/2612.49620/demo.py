#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ReCast（arXiv 2612.49620）核心思想复现：用三个输入预测循环 checkpoint + 稀疏修正。

论文要点：混合模型每个缓存分支点要恢复循环矩阵。ReCast 用该层短卷积已存的
三个输入预测该矩阵，学习测量值修正预测，自适应 per-head scale + 稀疏 outlier 保护。
ReCast-3 比双轴 4-bit 量化器省 40% 存储（1.50 vs 2.50 MiB），总变分降 29.6%，
准确率差 0.12pp 以内。大 checkpoint 池用 ReCast-KV 从 attention KV 推断更长历史重放。
本脚本复现预测 + 稀疏修正的存储-失真权衡：
  1) 三输入线性预测器逼近目标循环状态；
  2) 稀疏存储最大残差显著降低失真，且只花少量字节；
  3) 与"全部 4-bit 均匀量化"比较存储与失真。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

torch.manual_seed(0)
H, N = 8, 64        # head 数、状态维
P = 32              # 预测器参数量 per head (三输入合成)
N_STATE = 256       # 模拟的 checkpoint 数


def quant4(x):
    s = (x.max() - x.min()).clamp_min(1e-8) / 15
    return ((x - x.min()) / s).round().clamp(0, 15) * s + x.min()


def main():
    g = torch.Generator().manual_seed(0)
    # 合成：状态 = 三输入的固定线性组合 + 低秩噪声 + 稀疏大 outlier
    U = torch.randn(3, N, generator=g)
    X3 = torch.randn(N_STATE, 3, generator=g)
    states = X3 @ U + 0.05 * torch.randn(N_STATE, N, generator=g)
    out_idx = torch.randperm(N_STATE * N, generator=g)[: N_STATE * N // 100]
    states.view(-1)[out_idx] += 3.0  # 1% 稀疏 outlier

    # ReCast: 三输入预测器（岭回归估计）+ 稀疏 outlier 存储
    lam = 1e-3
    Wpred = torch.linalg.solve(X3.T @ X3 + lam * torch.eye(3), X3.T @ states)
    pred = X3 @ Wpred
    resid = states - pred
    total_var = lambda a, b: (a - b).abs().mean().item()

    k_sparse = resid.numel() // 100
    top = torch.topk(resid.abs().view(-1), k_sparse)
    sparse_fix = torch.zeros_like(resid)
    sparse_fix.view(-1)[top.indices] = resid.view(-1)[top.indices]
    recast_rec = pred + sparse_fix

    # 基线：全部 4-bit（每元素 4 bit）；ReCast：fp16 预测器 + fp16 outlier
    q4 = quant4(states)
    bytes_q4 = states.numel() * 4 / 8
    bytes_recast = (3 * N * H) * 2 + k_sparse * (2 + 4)  # fp16 值 + fp32 位置
    print(f"总变分   4-bit 基线: {total_var(states, q4):.4f}")
    print(f"总变分   ReCast(预测+1%稀疏修正): {total_var(states, recast_rec):.4f}  "
          f"(论文: -29.6%)")
    print(f"相对存储 4-bit: {bytes_q4 / 1024:.1f} KiB vs ReCast: {bytes_recast / 1024:.2f} KiB"
          f"  (合成规模下趋势与论文 40% 节省一致方向)")
    print(f"纯预测(无修正)总变分: {total_var(states, pred):.4f} -> 稀疏修正贡献 "
          f"{(1 - total_var(states, recast_rec) / total_var(states, pred)) * 100:.1f}% 的失真削减")


if __name__ == "__main__":
    main()
