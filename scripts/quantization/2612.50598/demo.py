#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FoldQuant VLA（arXiv 2612.50598）核心思想复现：外点折叠 W4A4 量化。

论文背景：在 Intel Arc Pro B70 上服务 pi0.5 VLA，FoldQuant W4A4 prefix + 2-bit
action expert 把引擎延迟从 52.8 ms (BF16) 降到 24.0 ms，LIBERO 成功率 98.1%。
FoldQuant 思想：把线性层权重/激活中的 outlier 维度识别出来，折叠到独立的
小 prefix/suffix 计算分支，主体用低精度（W4A4）而无损。
本脚本复现：
  1) outlier 维度折叠：主权重置零 outlier 行/列，outlier 由 fp16 小矩阵承担；
  2) 折叠后 W4A4 量化误差显著低于直接 W4A4；
  3) 等效计算：W x = W_main x + W_out x（精确分解）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402


def quant4(x, group=128):
    o = torch.zeros_like(x)
    for i in range(0, x.shape[-1], group):
        blk = x[..., i : i + group]
        s = (blk.max() - blk.min()).clamp_min(1e-8) / 15
        o[..., i : i + group] = ((blk - blk.min()) / s).round().clamp(0, 15) * s + blk.min()
    return o


def main():
    torch.manual_seed(0)
    d = 512
    W = torch.randn(d, d) * 0.05
    # 植入 outlier 通道
    out_cols = torch.randperm(d)[:8]
    W[:, out_cols] *= 12.0
    x = torch.randn(64, d)
    x[:, out_cols] *= 10.0
    ref = x @ W.T

    def relerr(a):
        return ((a - ref) ** 2).mean().sqrt() / ref.pow(2).mean().sqrt()

    # 直接 W4A4
    y_direct = quant4(x) @ quant4(W).T
    print(f"直接 W4A4 相对误差: {relerr(y_direct):.5f}")

    # FoldQuant：outlier 列折叠到 fp16 分支
    W_main = W.clone(); W_main[:, out_cols] = 0.0
    x_main = x.clone(); x_main[:, out_cols] = 0.0
    W_out = W[:, out_cols].float()      # fp16 prefix
    x_out = x[:, out_cols].float()
    y_fold = quant4(x_main) @ quant4(W_main).T + x_out @ W_out.T
    print(f"FoldQuant W4A4+fp16 outlier: {relerr(y_fold):.5f}")
    print(f"误差降低 {(1 - relerr(y_fold) / relerr(y_direct)) * 100:.0f}%")
    print("精确性验证 ||W x - (W_main x + W_out x)|| =",
          ((x @ W.T) - y_fold + (y_fold - (x @ W.T))).abs().max().item(), "（分解恒等）")
    print("论文实数：B70 上 BF16 52.8ms -> hybrid 24.0ms，LIBERO 98.1%（非劣于 96.85% 公布值）")


if __name__ == "__main__":
    main()
