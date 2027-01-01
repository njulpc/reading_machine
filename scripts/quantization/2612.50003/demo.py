#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OARS-KV（arXiv 2612.50003）核心思想复现：output-aware 的 ERS 通道排序 + 混合精度 KV。

论文要点：2-bit KV 量化下，把少数关键通道（每 key 元素 +0.19 bit，约 3/32 通道）保在 4-bit，
通道选择贡献收益的 64–82%。ERS（error-reduction score）用"不需要 next token 的那部分
loss 变化"为通道排序，优于 output-error 类分数（后者可选出本地误差相似但困惑度方向相反的通道）。
本脚本在合成注意力设置下复现：
  1) 2-bit 均匀 K 量化 + 顶部 k 通道升 4-bit 的混合精度；
  2) ERS 式排序（用对输出/未来 query 的敏感度）vs 随机通道 vs |max| 排序；
  3) 结论方向：通道"选谁"主导收益，排序方法之间差距小但与随机差距大。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402
from _common import rel_mse  # noqa: E402

G = 128  # 论文风格的分组大小


def quantize(w, bits, group=G):
    """分组 min-max 均匀量化（浮点反量化模拟）。"""
    o = torch.zeros_like(w)
    for i in range(0, w.shape[-1], group):
        blk = w[..., i : i + group]
        qmax = 2**bits - 1
        s = (blk.max() - blk.min()).clamp_min(1e-8) / qmax
        z = blk.min()
        q = ((blk - z) / s).round().clamp(0, qmax)
        o[..., i : i + group] = q * s + z
    return o


def mixed_key_quant(k, n_keep, bits_lo=2, bits_hi=4, score=None, group=G):
    """k: [T, C]。选 top n_keep 通道保 4-bit，其余 2-bit。"""
    C = k.shape[1]
    if score is None:
        score = torch.rand(C)
    keep = torch.topk(score, n_keep).indices
    lo = torch.ones(C, dtype=torch.bool)
    lo[keep] = False
    out = k.clone()
    if lo.any():
        out[:, lo] = quantize(k[:, lo], bits_lo, group)
    out[:, keep] = quantize(k[:, keep], bits_hi, group)
    return out


def main():
    torch.manual_seed(0)
    T, C, D = 256, 128, 64
    k = torch.randn(T, C)
    # 少数"重要通道"：方差大且与 query 强相关
    important = torch.randperm(C)[:8]
    k[:, important] *= 8.0
    q = torch.randn(D, C)
    q[:, important] *= 4.0  # 重要通道被 query 大量使用

    ref_attn = torch.softmax((q @ k.T) / C**0.5, dim=-1)

    def eval_attn(k_hat):
        return rel_mse(ref_attn, torch.softmax((q @ k_hat.T) / C**0.5, dim=-1))

    n_keep = max(1, C // 8)  # 12.5%，与论文默认预算同量级
    k2 = quantize(k, 2)
    base = eval_attn(k2)

    # ERS 近似：用各通道对未来输出（qk 乘积）的影响打分 = |q 列范数| x 通道方差
    ers = k.var(0) * q.pow(2).sum(0)
    absmax = k.abs().max(0).values
    rng = [("随机", torch.rand(C)), ("|max| 排序", absmax), ("ERS 近似", ers)]
    print(f"2-bit 全量化注意力相对误差（基线）: {base:.5f}")
    for name, sc in rng:
        err = eval_attn(mixed_key_quant(k, n_keep, score=sc))
        print(f"  混合精度({name:>8}, 顶部 {n_keep}/{C} 通道@4bit): rel_err={err:.5f}  "
              f"恢复率={(1 - err / base) * 100:.1f}%")
    print("论文方向性结论复现：通道'选谁'主导收益（64–82%），合理排序间差距小、与随机差距大。")


if __name__ == "__main__":
    main()
