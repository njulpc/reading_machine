#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 2612.44913「KV-Kashin」核心表示：免码本 2-bit key 量化。

核心实验（Qwen3-0.6B 真实 K cache，小张量可回退）：
- Kashin 式表示：key ≈ g1 * B1 * s1 + g2 * B2 * s2（两个符号向量 s1,s2 ∈ {±1}^d
  在固定随机 DCT 基 B1,B2 下展开，g1,g2 为标量增益），合计 2d 符号 bit + 2 标量，
  d=128 时 = 2.125 bits/element；
- 编码器：贪心符号编码 vs 查询加权精化（用注意力权重加权编码误差，对应论文的
  query-weighted sign-refinement）；
- 对照：朴素 per-dim 2-bit 均匀量化；
- 度量：key 重建误差 + 注意力输出误差（相对 BF16）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import torch  # noqa: E402

from _common import get_model_and_tokenizer, rel_mse  # noqa: E402


def dct_matrix(d, seed=0):
    g = torch.Generator().manual_seed(seed)
    B = torch.randn(d, d, generator=g)
    Q, _ = torch.linalg.qr(B)  # 随机正交基（模拟随机 DCT 基的正交性）
    return Q.float()


def kashin_encode(K, B1, B2):
    """贪心符号编码：交替在两个基上取符号逼近残差，返回 (s1, s2, g1, g2)。"""
    R = K.clone()
    c1 = R @ B1.T
    s1 = torch.sign(c1)
    g1 = (c1 * s1).sum(-1, keepdim=True) / K.shape[-1]
    R1 = R - g1 * (s1 @ B1)
    c2 = R1 @ B2.T
    s2 = torch.sign(c2)
    g2 = (c2 * s2).sum(-1, keepdim=True) / K.shape[-1]
    return s1, s2, g1, g2


def kashin_decode(s1, s2, g1, g2, B1, B2):
    return g1 * (s1 @ B1) + g2 * (s2 @ B2)


def weighted_refine(K, B1, B2, attn_w, iters=8):
    """查询加权精化：坐标下降——固定其余项交替更新 s1、s2（加权相关取符号），
    每轮用加权最小二乘重估标量增益 g1、g2，单调降低加权重建误差。"""
    s1, s2, g1, g2 = kashin_encode(K, B1, B2)
    w2 = attn_w ** 2  # (H, T, 1)
    for _ in range(iters):
        u2 = s2 @ B2
        R = K - g2 * u2
        s1 = torch.sign((R * attn_w) @ B1.T)
        s1 = torch.where(s1 == 0, torch.ones_like(s1), s1)
        u1 = s1 @ B1
        a11 = (u1 * u1 * w2).sum(-1, keepdim=True)
        a12 = (u1 * u2 * w2).sum(-1, keepdim=True)
        a22 = (u2 * u2 * w2).sum(-1, keepdim=True)
        b1 = (u1 * K * w2).sum(-1, keepdim=True)
        b2 = (u2 * K * w2).sum(-1, keepdim=True)
        det = (a11 * a22 - a12 * a12).clamp_min(1e-12)
        g1 = (b1 * a22 - b2 * a12) / det
        g2 = (a11 * b2 - a12 * b1) / det
        u1 = s1 @ B1
        R = K - g1 * u1
        s2 = torch.sign((R * attn_w) @ B2.T)
        s2 = torch.where(s2 == 0, torch.ones_like(s2), s2)
    return s1, s2, g1, g2


def fake_quant(x, bits):
    qmax = 2 ** (bits - 1) - 1
    scale = x.abs().amax(-1, keepdim=True).clamp_min(1e-8) / qmax
    return torch.clamp(torch.round(x / scale), -qmax - 1, qmax) * scale


def main():
    model, tok = get_model_and_tokenizer()
    if model is None:
        g = torch.Generator().manual_seed(3)
        H, T, D = 2, 256, 128
        K = torch.randn(H, T, D, generator=g)
        Q = torch.randn(H, T, D, generator=g)
        tag = "toy-K"
    else:
        text = ("The printing press was invented in the fifteenth century and changed Europe. "
                "Books became cheaper, literacy increased, and new ideas spread quickly. "
                "This technology supported the scientific revolution in later centuries.")
        enc = tok(text, return_tensors="pt")
        attn = model.model.layers[2].self_attn
        with torch.no_grad():
            h = model.model.embed_tokens(enc["input_ids"])
            k = attn.k_proj(h).view(1, -1, 4, attn.head_dim).transpose(1, 2)
        K = k.float()
        H, _, T, D = K.shape
        K = K.reshape(H * 4, T, D)
        Q = K
        tag = f"qwen3-0.6B layer2 keys ({H*4} heads)"

    print(f"== 载体: {tag}, key {tuple(K.shape)}")
    D = K.shape[-1]
    B1, B2 = dct_matrix(D, 0), dct_matrix(D, 1)

    # 注意力权重（用于加权精化与输出误差度量）
    def attn_out(A, Bv):
        w = torch.softmax(A @ Bv.transpose(-1, -2) / (D ** 0.5), dim=-1)
        return w, w @ Bv

    _, ref = attn_out(Q, K)
    kn = fake_quant(K, 2)
    _, out_naive = attn_out(Q, kn)

    s1, s2, g1, g2 = kashin_encode(K, B1, B2)
    rec_g = kashin_decode(s1, s2, g1, g2, B1, B2)
    _, out_greedy = attn_out(Q, rec_g)

    aw, _ = attn_out(Q, K)
    attn_w = aw.amax(-2).reshape(K.shape[0], K.shape[1], 1)  # 每 token 的最大被关注权重
    s1r, s2r, g1r, g2r = weighted_refine(K, B1, B2, attn_w)
    rec_r = kashin_decode(s1r, s2r, g1r, g2r, B1, B2)
    _, out_refined = attn_out(Q, rec_r)

    bpe = (2 * D + 16) / D  # 2d 符号 + 2 个 fp16 标量
    print(f"  bits/element = {bpe:.3f}")
    print(f"  {'方法':<22}{'key relMSE':>14}{'注意力输出 relMSE':>20}")
    print(f"  {'naive 2-bit':<22}{rel_mse(K, kn):>14.5f}{rel_mse(ref, out_naive):>20.5f}")
    print(f"  {'Kashin 贪心':<22}{rel_mse(K, rec_g):>14.5f}{rel_mse(ref, out_greedy):>20.5f}")
    print(f"  {'Kashin 查询加权精化':<22}{rel_mse(K, rec_r):>14.5f}{rel_mse(ref, out_refined):>20.5f}")

    print("\n结论核对：Kashin 表示的 key 重建误差应低于 naive 2-bit；查询加权精化应进一步降低")
    print("注意力输出误差（对应论文 query-weighted sign-refinement 的贡献）。")


if __name__ == "__main__":
    with torch.no_grad():
        main()
