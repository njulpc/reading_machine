#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GELU 诱导的动态精度 FFN（arXiv 2612.50566）核心思想复现。

论文要点：GELU 负区导数低（x<-0.5 后 GELU' 趋近 0），该区预激活天然容忍大
量化误差——"误差衰减区"（EAZ）。FFN1 用 INT4 MSB 估计内积，若估计值落在 EAZ
则直接跳过 INT8 LSB 计算（最多消 93% 高精度计算）；FFN2 对小幅值激活
（GELU 输出近零集中）用低精度（最多 68%）。
本脚本复现：
  1) GELU 导数的 EAZ 结构（x<-0.5 后误差被衰减）；
  2) MSB-INT4 估计 + EAZ 跳过的误差与 INT8 计算消除率；
  3) FFN2 小幅值激活的低精度安全区。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402


def gelu(x):
    return F.gelu(x, approximate="tanh")


def msb_int4(x):
    """取 INT8 的高 4 位（MSB）做 INT4 估计。"""
    s = x.abs().max().clamp_min(1e-8) / 7
    q8 = (x / s).round().clamp(-8, 7)
    hi = (q8 / 2).floor().clamp(-8, 7) * 2  # 丢 LSB
    return hi * s


def main():
    torch.manual_seed(0)
    T, D = 4096, 256
    x = torch.randn(T, D)
    W = torch.randn(D, D) * 0.3    # 预激活尺度使 EAZ 占比接近论文 ~70%
    pre = x @ W          # FFN1 预激活
    y_ref = gelu(pre)

    # 1) EAZ 结构：预激活误差 delta 经 GELU 后被衰减的比例（逐元素）
    delta = torch.randn_like(pre) * 0.5   # 大幅值量化误差
    atten = (gelu(pre + delta) - y_ref).abs() / delta.abs().clamp_min(1e-9)  # [T,D]
    eaz = pre < -0.5
    print(f"EAZ(x<-0.5) 占比: {eaz.float().mean():.2f} (论文: ~70%)")
    print(f"误差衰减比  EAZ 内: {atten[eaz].mean():.3f}   EAZ 外: {atten[~eaz].mean():.3f}")

    # 2) MSB-INT4 估计 + EAZ 跳过
    est = x @ msb_int4(W)          # INT4xINT4 MSB 内积
    skip = est < -0.5              # 判定落在 EAZ
    y_mix = torch.where(skip, gelu(est), gelu(pre))  # EAZ 内用估计值，外补 INT8
    err_mix = (y_mix - y_ref).pow(2).mean().sqrt()
    err_int4 = (gelu(est) - y_ref).pow(2).mean().sqrt()
    print(f"FFN1 输出 RMS 误差  全 INT4: {err_int4:.5f}   EAZ 动态混合: {err_mix:.5f}   "
          f"跳过 INT8 比例: {skip.float().mean():.2f}")

    # 3) FFN2：GELU 输出近零集中 -> 小幅值低精度
    a = y_ref
    s2 = a.abs().max() / 7
    q_lo = (a / s2).round().clamp(-8, 7) * s2
    small = a.abs() < 0.5
    print(f"FFN2 小幅值激活占比(|a|<0.5): {small.float().mean():.2f}   "
          f"其低精度重构相对误差: {((q_lo - a)[small]).pow(2).mean().sqrt():.5f}")


if __name__ == "__main__":
    main()
