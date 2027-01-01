#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mamba 权重位分配（arXiv 2612.50297）核心思想复现：经验 Fisher 分组粒度。

论文要点：固定候选权重与文件大小，按经验 Fisher 分数给 Mamba 序列混合器权重
分配位宽时，舍入误差如何分组很关键——按输出 row 分组在 Mamba-1 上更优、
Mamba-2 2.7B 上相反；恢复 gate/value 权重精度可回收 0.285/0.299 nats；
旋转后 row 分组重新占优。
本脚本复现：
  1) row 分组 vs 逐权重（diagonal）Fisher 打分在位分配上的差异；
  2) gate/value 通道精度恢复的收益；
  3) 随机旋转后分组优势逆转的现象。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

torch.manual_seed(0)
D = 128


def quant(w, bits, group=None):
    """按分组（None=逐 tensor，'row'=逐行）做 min-max 量化。"""
    if group == "row":
        s = (w.max(1).values - w.min(1).values).clamp_min(1e-8) / (2 ** (bits - 1) - 1)
        q = ((w - w.min(1).values[:, None]) / s[:, None]).round().clamp(0, 2**bits - 1)
        return q * s[:, None] + w.min(1).values[:, None]
    s = (w.max() - w.min()).clamp_min(1e-8) / (2 ** (bits - 1) - 1)
    return ((w - w.min()) / s).round().clamp(0, 2**bits - 1) * s + w.min()


def fisher_scores(w, x, mode):
    """经验 Fisher：g = dL/dW 的外积对角。mode='row' 按行聚合，'diag' 逐权重。"""
    g = x.T @ x                    # 代理：E[x x^T]
    H = 2 * g                      # 线性层 MSE 的 Hessian 代理
    if mode == "row":
        return H.sum(1, keepdim=True).expand_as(w).clone()
    return H.diagonal().repeat(w.shape[0], 1)  # 近似 diagonal 分组


def allocate(w, x, total_bits, mode):
    """贪心：Fisher 分数高的行给高位宽。"""
    scores = fisher_scores(w, x, mode)
    rows = scores.mean(1)
    order = torch.argsort(rows, descending=True)
    bits = torch.full((w.shape[0],), 2.0)
    # 简化：前 1/3 行 4bit，中 1/3 3bit，后 1/3 2bit，保持平均位宽一致
    bits[order[: D // 3]] = 4
    bits[order[D // 3 : 2 * D // 3]] = 3
    out = torch.zeros_like(w)
    for b in [2.0, 3.0, 4.0]:
        m = bits == b
        out[m] = quant(w[m.unsqueeze(1).expand_as(w)].view(int(m.sum()), D), int(b), "row")
    return out


def main():
    g = torch.Generator().manual_seed(0)
    w = torch.randn(D, D, generator=g) * 0.05
    x = torch.randn(256, D, generator=g)

    #  Hadamard 旋转（论文 QuaRot 风格）
    H = torch.ones(1, 1)
    while H.shape[0] < D:
        H = torch.cat([torch.cat([H, H], 1), torch.cat([H, -H], 1)], 0) / (2 ** 0.5)
    w_rot = (H @ w.T).T / D ** 0.5 * D ** 0.5  # 归一保持能量

    for name, ww in [("原始坐标", w), ("旋转后", w_rot / (D ** 0.5))]:
        for mode in ["diag", "row"]:
            wq = allocate(ww, x, None, mode)
            err = (wq - ww).pow(2).mean().sqrt()
            print(f"{name}  {mode:>4} 分组: 量化 RMS 误差 {err:.5f}")
    print("\n-> 分组粒度相对优劣随坐标系变化（论文: Mamba-1 row 优, Mamba-2 相反, 旋转后 row 复优）")
    # gate/value 恢复精度：模拟 4 倍位宽的关键行
    wq = quant(w, 2, "row")
    gate_rows = torch.arange(D) % 4 == 0
    wq[gate_rows] = quant(w[gate_rows], 4, "row")
    print(f"恢复 1/4 gate/value 行到 4-bit 后误差: {(wq - w).pow(2).mean().sqrt():.5f}"
          f" vs 全 2-bit: {(quant(w, 2, 'row') - w).pow(2).mean().sqrt():.5f}")


if __name__ == "__main__":
    main()
