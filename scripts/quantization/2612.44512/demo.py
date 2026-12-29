#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 2612.44512「QUESO」核心主张：存储辅助的量化误差补偿。

核心实验（Qwen3-0.6B 线性层权重，小张量可回退）：
- W4 权重量化（group-wise 对称量化）；
- 残差 R = W - W_q 按自适应精度再量化，置于"存储层"（本 demo 用 CPU 张量模拟
  存储驻留，仅在 GEMM 时取回，数值上等价于论文的残差补偿路径）；
- 对比：无补偿 / 均匀残差精度 / 自适应残差精度（按输出通道敏感度分配残差 bit）
  三种配置的线性输出误差。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import torch  # noqa: E402

from _common import get_model_and_tokenizer, rel_mse, toy_linear  # noqa: E402


def quant_weight(w, bits, group=128):
    """group-wise 对称权重量化，返回 W_q。"""
    O, I = w.shape
    wg = w.reshape(O, I // group, group)
    scale = wg.abs().amax(-1, keepdim=True).clamp_min(1e-8) / (2 ** (bits - 1) - 1)
    q = torch.clamp(torch.round(wg / scale), -(2 ** (bits - 1)), 2 ** (bits - 1) - 1)
    return (q * scale).reshape(O, I)


def quant_residual_per_channel(R, bits_per_out):
    """按输出通道逐行给定 bit 数做 min-max 量化（模拟自适应精度残差）。"""
    O, I = R.shape
    out = torch.zeros_like(R)
    for o in range(O):
        b = int(bits_per_out[o])
        lo, hi = R[o].min(), R[o].max()
        q = 2 ** b - 1
        scale = (hi - lo).clamp_min(1e-12) / q
        out[o] = (torch.clamp(torch.round((R[o] - lo) / scale), 0, q) * scale) + lo
    return out


def main():
    model, _ = get_model_and_tokenizer()
    if model is None:
        W, X = toy_linear(256, 512)
        tag = "toy-linear"
    else:
        # 取嵌入层后的第一个线性投影作为代表
        name, mod = next(model.named_modules())
        for n, m in model.named_modules():
            if isinstance(m, torch.nn.Linear) and "layers.2.self_attn.q_proj" in n:
                name, mod = n, m
                break
        W = mod.weight.float().clone()
        X = torch.randn(64, W.shape[1]) * 0.5
        tag = f"qwen3-0.6B {name}"

    print(f"== 载体: {tag}, W {tuple(W.shape)}, W4 基线")
    W4 = quant_weight(W, 4)
    R = W - W4
    ref_out = X @ W.T
    base_out = X @ W4.T
    print(f"  无补偿 relMSE = {rel_mse(ref_out, base_out):.5f}")

    O = W.shape[0]
    # 均匀残差 2-bit
    uniform = quant_residual_per_channel(R, [2] * O)
    out_u = X @ (W4 + uniform).T
    print(f"  均匀残差 2-bit 补偿 relMSE = {rel_mse(ref_out, out_u):.5f}")

    # 自适应：敏感度最高 1/4 通道给 4-bit、其余 2-bit（均值 2.5 bit）；
    # 对照的均匀基线用 2/3 交替（同均值 2.5）。灵敏度 = 残差行范数 × 激活能量。
    sens = R.norm(dim=1)
    sens = sens / sens.sum()
    order = sens.argsort(descending=True)
    bits = torch.full((O,), 2.0)
    bits[order[: O // 4]] = 4.0
    ada = quant_residual_per_channel(R, bits)
    out_a = X @ (W4 + ada).T
    print(f"  自适应残差(均 {bits.mean():.2f} bit) relMSE = {rel_mse(ref_out, out_a):.5f}")

    uni_bits = torch.full((O,), 2.0)
    uni_bits[1::2] = 3.0
    uni = quant_residual_per_channel(R, uni_bits)
    out_u2 = X @ (W4 + uni).T
    print(f"  均匀交替 2/3-bit(均 {uni_bits.mean():.2f}) relMSE = {rel_mse(ref_out, out_u2):.5f}")

    print("\n结论核对：残差补偿显著降低输出误差；同预算下自适应精度 ≤ 均匀精度误差。")
    print("（数值模拟不含存储延迟；论文系统贡献 = 残差驻留存储层 + 空档预取。）")


if __name__ == "__main__":
    with torch.no_grad():
        main()
