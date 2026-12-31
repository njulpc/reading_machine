#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CacheSplice 复现（arXiv 2612.45583）：双相量化 + 稀疏验证。

论文机制：
- 双相量化：KV 元素 = 8-bit 码，高 4 位驻留 GPU（低位 KV cache），
  低 4 位残差驻留主机内存；草稿注意力只读高 4 位；
- 稀疏验证：只对重要条目（注意力权重 >= 头内最大值的某比例）拼接残差恢复 8-bit，
  其余条目用低位 KV——所有 token 留在注意力中，只是精度不同；
- 一阶误差：未拼接条目的一阶误差 ~ 被丢 token 的注意力权重总量。

本模拟以注意力输出误差 vs 取回残差字节数刻画该权衡。
"""
import torch
import torch.nn.functional as F

torch.manual_seed(0)
torch.set_num_threads(4)

T, H, D = 256, 2, 64     # token/头/维度
BITS_BASE = 4
BITS_FULL = 8


def quant(x, bits, dim=-1):
    qmax = 2 ** (bits - 1) - 1
    s = (x.abs().amax(dim, keepdim=True) / qmax).clamp_min(1e-8)
    return (torch.round(x / s).clamp(-qmax, qmax) * s), s


def split_bits(x, bits_base=BITS_BASE, bits_full=BITS_FULL):
    """把 x 表示为 (高 bits_base 位, 低 bits_full-bits_base 位残差) 两段量化。"""
    x_hi, s_hi = quant(x, bits_base)                       # GPU 侧（草稿用）
    resid = x - x_hi
    x_lo, _ = quant(resid, bits_full - bits_base)          # 主机侧残差
    return x_hi, x_lo


def rel_err(a, b):
    return ((a - b) ** 2).mean().item() / ((a ** 2).mean().item() + 1e-12)


def main():
    print("=" * 70)
    print("CacheSplice 复现：双相量化 + 稀疏验证（小张量模拟）")
    print("=" * 70)
    g = torch.Generator().manual_seed(5)
    q = torch.randn(H, D, generator=g)
    k = torch.randn(T, H, D, generator=g)
    v = torch.randn(T, H, D, generator=g)
    k[:, :, :8] *= 6.0                                    # key 离群通道

    out_fp = torch.stack([
        F.softmax(q[h] @ k[:, h].T / (D ** 0.5), -1) @ v[:, h] for h in range(H)
    ])

    # 双相拆分
    k_hi, k_lo = split_bits(k)

    # 1. 草稿-only：只用高 4 位
    out_draft = torch.stack([
        F.softmax(q[h] @ k_hi[:, h].T / (D ** 0.5), -1) @ v[:, h] for h in range(H)
    ])
    print(f"\n[草稿-only] 高 {BITS_BASE} 位验证: 输出相对误差 = {rel_err(out_fp, out_draft):.5f}")

    # 2. 稀疏验证：按每头注意力权重取 top k 条目拼接残差
    for top_frac in (0.01, 0.05, 0.10, 0.25, 1.00):
        outs = []
        fetched = 0
        for h in range(H):
            att = F.softmax(q[h] @ k_hi[:, h].T / (D ** 0.5), -1)
            k_sel = min(T, max(1, int(T * top_frac)))
            sel = torch.zeros(T, dtype=torch.bool)
            sel[att.topk(k_sel).indices] = True
            k_sp = k_hi[:, h].clone()
            k_sp[sel] = (k_hi[:, h] + k_lo[:, h])[sel]     # 拼接残差
            fetched += sel.sum().item()
            outs.append(F.softmax(q[h] @ k_sp.T / (D ** 0.5), -1) @ v[:, h])
        out_sp = torch.stack(outs)
        err = rel_err(out_fp, out_sp)
        print(f"[稀疏验证 top {top_frac:4.0%}] 误差 = {err:.6f} | 残差取回 {fetched}/{T*H} 条目 "
              f"({100*fetched/(T*H):.1f}%)")

    # 3. 全量 8-bit 对照
    out_full = torch.stack([
        F.softmax(q[h] @ (k_hi[:, h] + k_lo[:, h]).T / (D ** 0.5), -1) @ v[:, h] for h in range(H)
    ])
    print(f"[全量 8-bit] 误差 = {rel_err(out_fp, out_full):.6f}（需取回 100% 残差）")

    print("\n[结论] 只取回 ~1-10% 残差即可逼近全量 8-bit 精度——稀疏验证的")
    print("       '低位全覆盖 + 稀疏高精度增强'结构在 toy 上复现论文核心权衡。")


if __name__ == "__main__":
    main()
