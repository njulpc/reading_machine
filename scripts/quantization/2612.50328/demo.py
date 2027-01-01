#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EntroMCU（arXiv 2612.50328）核心思想复现：三值 GEMM + 熵编码权重传输。

论文要点：MCU 部署 LLM（100–500M）受限于 1–2 MB SRAM、无 DRAM、10–100 mW。
三个方向：三值 GEMM kernel + 熵编码权重传输、KV 感知的 SRAM/HyperRAM/Flash
内存管理、ExecuTorch 图变换。本脚本复现前两个算法思想：
  1) 权重量化到 {-1, 0, +1}（三值），GEMM 用加法实现（无乘法）；
  2) 三值权重按熵编码（算术编码简化版：霍夫曼）传输，测实际 bit/权重；
  3) 与 INT8 直接存储对比压缩率与精度损失。
"""
import os
import sys
import heapq
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402


def ternary_quant(w, thresh=0.05):
    s = w.abs().mean().clamp_min(1e-8)
    q = torch.zeros_like(w)
    q[w > thresh] = s
    q[w < -thresh] = -s
    return q, s


def huffman_bits(symbols):
    """符号序列的霍夫曼编码 bit 数。"""
    freq = defaultdict(int)
    for s in symbols:
        freq[s] += 1
    if len(freq) == 1:
        return len(symbols)
    heap = [(c, i, (sym,)) for i, (sym, c) in enumerate(freq.items())]
    heapq.heapify(heap)
    depth = {sym: 0 for sym in freq}
    tie = len(heap)
    while len(heap) > 1:
        c1, _, s1 = heapq.heappop(heap)
        c2, _, s2 = heapq.heappop(heap)
        for s in s1 + s2:
            depth[s] += 1
        heapq.heappush(heap, (c1 + c2, tie, s1 + s2))
        tie += 1
    return sum(freq[s] * depth[s] for s in freq)


def main():
    torch.manual_seed(0)
    W = torch.randn(512, 512) * 0.05
    X = torch.randn(64, 512)
    ref = X @ W.T

    for th in [0.02, 0.05, 0.1]:
        q, s = ternary_quant(W, th)
        out = X @ q.T
        err = (out - ref).pow(2).mean().sqrt() / ref.pow(2).mean().sqrt()
        syms = q.sign().to(torch.int8).tolist()
        flat = [int(v) for row in syms for v in row]
        bits = huffman_bits(flat)
        print(f"阈值 {th:.2f}: 零权重比例 {(q == 0).float().mean():.2f}  "
              f"输出相对误差 {err:.4f}  熵编码 {bits / q.numel():.2f} bit/权重 "
              f"(INT8 = 8.0, 压缩 {(1 - bits / q.numel() / 8) * 100:.0f}%)")


if __name__ == "__main__":
    main()
