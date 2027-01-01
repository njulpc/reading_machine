#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MambaMolt（arXiv 2612.48579）核心思想复现：低秩循环状态截断 + 读出加权截断。

论文要点：循环状态能量集中在少数奇异方向且随解码演化。MambaMolt 利用标量
衰减 + rank-one 写入递推，以增量 SVD 维护低秩因子（免稠密重构）；Readout-
Weighted Truncation (RWT) 按读出权重的重要性截断而非仅看奇异值，Head-Wise
Rank Calibration (HRC) 按头敏感度分配秩。平均秩 4 时 1.3–2.0 有效 bit/元素。
本脚本在小状态上数值验证：
  1) 衰减 + rank-one 写入的递推下，top 奇异方向的能量集中与漂移；
  2) 低秩截断（rank 1/4/8）的状态误差；
  3) RWT：按读出矩阵加权的截断在"读出相关误差"上优于纯奇异值截断。
注：为可读性，低秩基用稠密 SVD 重算模拟"增量 SVD 更新"的数值行为；
论文实现为免稠密重构的因子化更新（此处仅验证截断误差行为方向）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

torch.manual_seed(0)
N = 64               # 状态维


def make_step(g):
    u = torch.randn(N, 1, generator=g)
    v = torch.randn(1, N, generator=g)
    return 0.9, u @ v  # 标量衰减, rank-one 写入


def exact_state(T, g):
    s = torch.zeros(N, N)
    for _ in range(T):
        a, uv = make_step(g)
        s = a * s + uv
    return s


def truncated_track(T, g, rank, readout=None):
    """每步更新后做 SVD 截断到 rank；readout 给出时按读出重要性选方向（RWT）。"""
    s = torch.zeros(N, N)
    for _ in range(T):
        a, uv = make_step(g)
        s = a * s + uv
        U, S, Vt = torch.linalg.svd(s, full_matrices=False)
        if readout is not None and rank < U.shape[1]:
            # RWT：按读出权重 ||readout @ (U S)|| 选方向
            imp = (readout @ (U * S)).pow(2).sum(0)
            keep = torch.topk(imp, rank).indices.sort().values
            U, S, Vt = U[:, keep], S[keep], Vt[keep, :]
            s = (U * S) @ Vt
        else:
            s = (U[:, :rank] * S[:rank]) @ Vt[:rank, :]
    return s


def main():
    g = torch.Generator().manual_seed(0)
    T = 200
    s_ref = exact_state(T, g)
    e_total = s_ref.pow(2).sum()
    sv = torch.linalg.svdvals(s_ref)
    print(f"状态能量谱：top-1 奇异值占比 {sv[0] ** 2 / e_total * 100:.1f}%"
          f"（论文: Granite 97.66% / Mamba2-2.7B 88.66%，合成设置较低但集中）")
    for rank in [1, 4, 8]:
        g2 = torch.Generator().manual_seed(0)
        s_lr = truncated_track(T, g2, rank)
        err = (s_lr - s_ref).pow(2).sum() / e_total
        print(f"秩 {rank:2d} 截断: 相对状态误差 {err.item() * 100:6.2f}%")
    # RWT 对照：只读前 1/4 维时，RWT 读出误差应低于非加权
    readout = torch.zeros(1, N)
    readout[0, : N // 4] = 1.0
    g3 = torch.Generator().manual_seed(0)
    s_rwt = truncated_track(T, g3, 4, readout=readout)
    err_rwt = ((readout @ (s_rwt - s_ref)).pow(2).sum()
               / (readout @ s_ref).pow(2).sum().clamp_min(1e-12)).item()
    g4 = torch.Generator().manual_seed(0)
    s_plain = truncated_track(T, g4, 4)
    err_plain = ((readout @ (s_plain - s_ref)).pow(2).sum()
                 / (readout @ s_ref).pow(2).sum().clamp_min(1e-12)).item()
    print(f"读出相关误差  纯奇异值截断: {err_plain * 100:.3f}%   RWT 读出加权: {err_rwt * 100:.3f}%"
          f"  <- RWT 优先保住读出方向")


if __name__ == "__main__":
    main()
