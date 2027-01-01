#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Qwen3-0.6B 真实权重冒烟验证：对真实线性层权重执行量化算法。

各 <arxiv_id>/demo.py 以小张量验证论文算法数值行为（免下载、可复现）；
本脚本证明目标模型 Qwen3-0.6B 在本机 HF 缓存可用，并对真实权重执行
两种代表性量化算法（4-bit 分组量化 + 混合精度通道选择），供各复现扩展。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch  # noqa: E402

from _common import get_model_and_tokenizer, rel_mse  # noqa: E402


def quant(w, bits, group=128):
    o = torch.zeros_like(w)
    for i in range(0, w.shape[-1], group):
        blk = w[..., i : i + group]
        s = (blk.max() - blk.min()).clamp_min(1e-8) / (2**bits - 1)
        o[..., i : i + group] = ((blk - blk.min()) / s).round().clamp(0, 2**bits - 1) * s + blk.min()
    return o


def mixed_precision(w, keep_frac=0.125, bits_lo=2, bits_hi=4):
    """OARS-KV 风格：敏感输出通道保 4-bit，其余 2-bit（按输出行敏感度选通道）。"""
    out = w.clone()
    sens = w.pow(2).sum(1)                     # 输出行能量作为敏感度代理
    n_keep = max(1, int(w.shape[0] * keep_frac))
    keep = torch.topk(sens, n_keep).indices
    mask = torch.ones(w.shape[0], dtype=torch.bool)
    mask[keep] = False
    out[mask] = quant(w[mask], bits_lo)
    out[keep] = quant(w[keep], bits_hi)
    return out


def main():
    model, tok = get_model_and_tokenizer()
    if model is None:
        print("模型加载失败（离线缓存不可用），跳过真实权重验证")
        return
    print(f"模型加载成功: Qwen3-0.6B（{sum(p.numel() for p in model.parameters()) / 1e9:.2f}B 参数）")
    layer = model.model.layers[10]
    for name in ["q_proj", "k_proj", "v_proj", "o_proj"]:
        w = getattr(layer.self_attn, name).weight.float()
        x = torch.randn(64, w.shape[1])        # 合成激活（仅测权重路径误差）
        ref = x @ w.T
        r4 = rel_mse(x @ quant(w, 4).T, ref)
        r2 = rel_mse(x @ quant(w, 2).T, ref)
        rmix = rel_mse(x @ mixed_precision(w).T, ref)
        print(f"  layer10.{name} [{w.shape[0]}x{w.shape[1]}]: "
              f"W4 输出相对误差 {r4:.5f} | W2 {r2:.5f} | 混合精度(12.5%@4bit+其余2bit) {rmix:.5f}")
    print("-> 真实权重验证通过：目标模型本机可用，量化算法可在真实层上执行。")


if __name__ == "__main__":
    main()
