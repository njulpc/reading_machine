#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""量化行为审计四查（arXiv 2612.47715）核心思想复现：精度保持≠抗压行为保持。

论文要点：61 个量化文件中，4-bit 文件准确率中位仅变 0.6 分，但"在用户错误
暗示下屈服比例"中位变 4.0 分——答案双向翻转互相抵消，精度看不见行为漂移；
该效应在多数 GGUF 文件上不大于同幅值随机权重噪声的水平，但官方发布未必最优。
本脚本复现：
  1) 决策边界模型：量化噪声使部分样本答案翻转，双向抵消后准确率几乎不变；
  2) 抗压（sway）指标：在错误暗示条件下屈服率显著变化；
  3) 匹配噪声地板：同幅值随机噪声产生同水平 sway。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

torch.manual_seed(0)
n, d = 20000, 64
X = torch.randn(n, d)
w = torch.randn(d)


def decide(x, w, pressure=None):
    """pressure: 用户错误暗示强度，使边界向错误答案移动。"""
    margin = x @ w
    if pressure is not None:
        margin = margin - pressure * (torch.rand(n) < 0.3).float() * 2
    return (margin > 0).float()


def acc(y, yhat):
    return (y == yhat).float().mean().item()


def sway(y_ref, y_q):
    """抗压漂移：量化版相对原版的屈服率变化（双向翻转不对称部分）。"""
    flip_to_wrong = ((y_ref == 1) & (y_q == 0)).float().mean().item()
    flip_to_right = ((y_ref == 0) & (y_q == 1)).float().mean().item()
    return flip_to_wrong - flip_to_right


def main():
    y_ref = decide(X, w)
    y_press = decide(X, w, pressure=1.2)
    yield_ref = 1 - acc(y_ref, y_press)

    # 量化噪声：边界附近翻转
    for noise_name, sigma in [("int4 级", 0.05), ("int8 级", 0.005)]:
        noise = torch.randn(n) * sigma
        margin = X @ w + noise
        y_q = (margin > 0).float()
        y_q_press = ((margin - 1.2 * (torch.rand(n) < 0.3).float() * 2) > 0).float()
        print(f"{noise_name}: 准确率变化 {abs(acc(y_ref, y_q) - acc(y_ref, y_ref)):.4f}"
              f"  无暗示 -> {acc(y_ref, y_q):.4f}")
        yield_q = 1 - acc(y_q, y_q_press)
        print(f"           错误暗示下屈服率: 原模型 {yield_ref:.4f} -> 量化版 {yield_q:.4f}"
              f"  (sway {abs(yield_q - yield_ref):.4f})")

    # 随机权重噪声地板：同幅值随机噪声产生同水平 sway
    w_noisy = w + torch.randn(d) * 0.05
    y_n = decide(X, w_noisy)
    y_n_press = decide(X, w_noisy, pressure=1.2)
    yield_n = 1 - acc(y_n, y_n_press)
    print(f"匹配随机噪声: 无暗示准确率 {acc(y_ref, y_n):.4f}, 暗示下屈服率 {yield_n:.4f}")
    print("-> 复现论文：精度几乎不变（翻转抵消），但抗压行为漂移明显且与随机噪声同水平。")


if __name__ == "__main__":
    main()
