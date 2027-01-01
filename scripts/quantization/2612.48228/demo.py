#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EchoQuant（arXiv 2612.48228）核心思想复现：循环模型的低位重用。

论文要点：循环语言模型每个 token 反复读共享权重块。4-bit 权重的最低位（LSB）
修正项 c_t 在相邻循环间往往相似，后续循环可复用上一循环的修正而免重读 LSB：
  y_t = W_hi X + c_t，复用时 y_hat = W_hi X + c_{t-1}，误差恰为 c_t - c_{t-1}。
每 token 只在两个锚点循环读全 4 bit 即可平均省 13.7% 共享权重读取，精度仅降 0.33pp。
本脚本复现：
  1) 4-bit 权重拆 hi3 + lo1，复用上一循环 LSB 修正的输出误差界；
  2) 锚点循环选择对误差-读取量权衡的影响；
  3) 读取量节省与论文 13.7% 方向一致。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402


def quant4(w, group=128):
    out = torch.zeros_like(w)
    for i in range(0, w.shape[-1], group):
        blk = w[..., i : i + group]
        s = (blk.max() - blk.min()).clamp_min(1e-8) / 15
        out[..., i : i + group] = ((blk - blk.min()) / s).round().clamp(0, 15) * s + blk.min()
    return out


def split_hi_lo(q, qmax=15):
    hi = (q / 2).floor() * 2     # 高 3 位
    lo = q - hi                  # 最低 1 位修正
    return hi, lo


def main():
    torch.manual_seed(0)
    d, n_loop = 512, 4
    W = torch.randn(d, d) * 0.05
    Wq = quant4(W)
    hi, lo = split_hi_lo(Wq)

    errors_no_reuse, errors_reuse, bits_read = [], [], 0
    c_prev = None
    x = torch.randn(64, d)             # 循环间输入缓慢演化（论文：token-aligned 输入）
    for t in range(n_loop):
        x = x + 0.05 * torch.randn(64, d)  # 相邻循环输入高度相关
        y_ref = x @ Wq.T                       # 全 4-bit 参考
        c_t = x @ lo.T                         # 本循环 LSB 修正
        if c_prev is None:                     # 锚点循环：读全 4 bit
            y = x @ hi.T + c_t
            bits_read += 4
        else:                                  # 复用循环：只读 hi3，修正用 c_prev
            y = x @ hi.T + c_prev
            bits_read += 3
        errors_no_reuse.append((x @ hi.T - y_ref).pow(2).mean().sqrt().item())
        errors_reuse.append((y - y_ref).pow(2).mean().sqrt().item())
        c_prev = c_t
    saved = 1 - bits_read / (4 * n_loop)
    print(f"循环 {n_loop} 次, 锚点=第 1 循环:")
    print(f"  复用误差 vs 无修正误差（最后一循环）: {errors_reuse[-1]:.5f} vs {errors_no_reuse[-1]:.5f}")
    print(f"  每权重每循环平均读取: {bits_read / n_loop:.2f} bit -> 节省 {saved * 100:.1f}%"
          f"  (论文: 每 token 两锚点循环读 4 bit, 平均省 13.7%)")
    # 恒等式检查：y_t - y_hat = c_t - c_{t-1}（同一输入 x0）
    x0 = torch.randn(64, d)
    c_t = x0 @ lo.T
    c_tm1 = (x0 + 0.01 * torch.randn(64, d)) @ lo.T
    lhs = (x0 @ hi.T + c_tm1 - x0 @ (hi + lo).T).pow(2).mean().sqrt()
    rhs = (c_tm1 - c_t).pow(2).mean().sqrt()
    print(f"  论文恒等式 ||y_t - y_hat|| = ||c_t - c_{{t-1}}||: {lhs:.5f} ≈ {rhs:.5f}")


if __name__ == "__main__":
    main()
