#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MXFP4-BP211（arXiv 2612.50342）核心思想复现：渐进位平面分解与逐请求精度。

论文要点：把 OCP E2M1 的 4-bit 码元转置为三个 64KiB 页/128B cache line 不相交的
平面 [hi2 | mid1 | fine1]，用 5 个 SWAR 操作直接解包进 Blackwell FP4 Tensor Core，
实现 2/3/4-bit 逐请求精度、0 额外 RAM/磁盘/CUDA graph、4-bit 0-ULP 恢复。
balanced (3.04 bpw) 相对 L2 误差较独立 3-bit p3-trick 降 7.3%（0.215648 vs 0.232577）。
本脚本复现：
  1) 位平面编码/解码的 4-bit 逐位精确恢复（0-ULP）；
  2) 截断平面得 2/3-bit 渐进精度；
  3) balanced 位分配 vs p3-trick 式独立 3-bit 的误差对比。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402


def to_bits(x, n=4):
    return [(x >> i) & 1 for i in range(n)]


def from_bits(b):
    return sum(bit << i for i, bit in enumerate(b))


def bp211_encode(codes):
    """4-bit 码 -> [hi2 | mid1 | fine1] 三个位平面（存 int）。"""
    hi, mid, fine = [], [], []
    for c in codes:
        b = to_bits(c)
        hi.append((b[3] << 1) | b[2])   # 高 2 位
        mid.append(b[1])                # 中 1 位
        fine.append(b[0])               # 低 1 位
    return hi, mid, fine


def bp211_decode(hi, mid, fine, mode="4bit"):
    out = []
    for h, m, f in zip(hi, mid, fine):
        b3 = (h >> 1) & 1
        b2 = h & 1
        b1 = m if mode in ("3bit", "4bit") else 0
        b0 = f if mode == "4bit" else 0
        out.append((b3 << 3) | (b2 << 2) | (b1 << 1) | b0)
    return out


def p3_trick_3bit(codes):
    """对照：3-bit 独立方案——保留高 3 位、最低位置零（不丢符号/量程）。"""
    return [(c >> 1) << 1 for c in codes]


def main():
    torch.manual_seed(0)
    # E2M1 码元模拟：0..15 随机（真值对应 FP4 网格）
    codes = torch.randint(0, 16, (1024,)).tolist()
    hi, mid, fine = bp211_encode(codes)

    rec4 = bp211_decode(hi, mid, fine, "4bit")
    print(f"4-bit 恢复逐位一致（0-ULP）: {rec4 == codes}")
    rec3 = bp211_decode(hi, mid, fine, "3bit")
    rec2 = bp211_decode(hi, mid, fine, "2bit")
    match3 = sum(a == b for a, b in zip(rec3, codes)) / len(codes)
    match2 = sum(a == b for a, b in zip(rec2, codes)) / len(codes)
    print(f"3-bit 平面截断恢复一致率: {match3:.3f}   2-bit: {match2:.3f}（渐进精度）")

    # 数值误差：把码元映射到线性值网格（验证位平面机制，非 E2M1 逐值语义）
    def val(c):
        return (c % 16) / 15.0
    def mse(a, b):
        return sum((val(x) - val(y)) ** 2 for x, y in zip(a, b)) / len(a)

    # balanced 3.04bpw：hi2+mid1 全部保留，fine1 只保留 4% -> 平均 3.04 bit
    fine_partial = [f if torch.rand(1).item() < 0.04 else 0 for f in fine]
    rec_bal = bp211_decode(hi, mid, fine_partial, "4bit")
    e_bal = mse(rec_bal, codes)
    e_p3 = mse(p3_trick_3bit(codes), codes)
    print(f"相对 L2 误差  balanced(3.04bpw): {e_bal:.5f}   p3-trick 3bit: {e_p3:.5f}")
    print(f"balanced 改善 {(1 - e_bal / e_p3) * 100:.1f}%（论文: 7.3%）")


if __name__ == "__main__":
    main()
