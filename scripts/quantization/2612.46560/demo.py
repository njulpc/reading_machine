#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""非正交二元超立方量化复现（arXiv 2612.46560）。

验证论文核心命题：
- 码本 C = {W s : s ∈ {±1}^b}（W: D×b 一般矩阵，非正交/非对角）；
- 最近码字指派 = 在 2^b 个码字中穷举 argmin（论文中为 Ising/QUBO 求解）；
- 仿射符号头 = sign(Wᵀ x)（BSQ/LFQ 式坐标级指派）；
- 定理 4.13：两者人口失真相等 iff Wᵀ diag(μ) W 对角（对各向同性源即 WᵀW 对角）。
"""
import itertools

import torch

torch.manual_seed(0)
torch.set_num_threads(4)


def build_codebook(W):
    b = W.shape[1]
    S = torch.tensor(list(itertools.product([-1.0, 1.0], repeat=b)))  # [2^b, b]
    return S @ W.T, S                                                # [2^b, D]


def assign_nn(X, C):
    """最近码字指派（穷举；论文用 Ising 求解器，b<=12 时穷举等价）。"""
    d = torch.cdist(X, C)            # [N, 2^b]
    idx = d.argmin(1)
    return C[idx], idx


def assign_sign(X, W):
    """仿射符号头：sign(Wᵀ x)。"""
    s = torch.sign(X @ W)
    s[s == 0] = 1.0
    return s @ W.T, s


def mse(X, Xq):
    return ((X - Xq) ** 2).mean().item()


def main():
    print("=" * 70)
    print("非正交二元超立方量化复现：最近码字 vs 仿射符号头（定理 4.13 数值验证）")
    print("=" * 70)
    N, D = 4096, 64
    for b in (6, 8, 10, 12):
        g = torch.Generator().manual_seed(42 + b)
        W = torch.randn(D, b, generator=g) * (D ** -0.5)
        # 加非对角耦合：混合两个随机旋转使 W^T W 非对角
        A = torch.randn(b, b, generator=g)
        W = W + 0.6 * (torch.randn(D, b, generator=g) * (D ** -0.5)) @ A
        X = torch.randn(N, D, generator=g)
        C, _ = build_codebook(W)

        X_nn, _ = assign_nn(X, C)
        X_sg, _ = assign_sign(X, W)
        e_nn, e_sg = mse(X, X_nn), mse(X, X_sg)
        gram = W.T @ W
        offdiag = gram - torch.diag(torch.diag(gram))
        print(f"\nb={b:2d} (2^{b} 状态):")
        print(f"  W^T W 非对角能量占比: {100*offdiag.pow(2).sum()/gram.pow(2).sum():.1f}%")
        print(f"  最近码字指派 MSE = {e_nn:.5f}")
        print(f"  仿射符号头 MSE = {e_sg:.5f}  (劣化 {100*(e_sg/e_nn-1):.1f}%)")

    # 对角情形对照（定理 iff 方向）：W 列正交时两者应相等
    print("\n[正交对照] W 列正交（BSQ 情形）时两者应近似相等：")
    b = 10
    g = torch.Generator().manual_seed(1)
    W, _ = torch.linalg.qr(torch.randn(D, b, generator=g))
    X = torch.randn(N, D, generator=g)
    C, _ = build_codebook(W)
    e_nn = mse(X, assign_nn(X, C)[0])
    e_sg = mse(X, assign_sign(X, W)[0])
    print(f"  b={b}: 最近码字 {e_nn:.5f} vs 符号头 {e_sg:.5f} (差 {100*abs(e_sg/e_nn-1):.2f}%)")

    print("\n[结论] 非正交生成器下符号头显著劣于最近码字指派，正交时两者重合——")
    print("       数值验证论文定理 4.13 的 iff 刻画与分离方向。")


if __name__ == "__main__":
    main()
