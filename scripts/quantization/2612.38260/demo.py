#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.38260（Threshold Kernels）核心定理与反例。

论文核心（Thm 3.1/4.1）：
  - 两个数据集 𝒳/𝒳′ 在每个权重设置下二值化网络的损失完全相同，
    但 STE 训练在 𝒳 上收敛（T·L → c_K ≈ 2.0613）、在 𝒳′ 上损失线性增长；
  - 阈值核 K（按阈值穿越频率加权跳跃，式 5）预测正确结果，
    而 STE 梯度 Gram 矩阵 G⁰（式 6）把两个任务排序排反（预测 c_G 1.798 vs 0.1546）。

本 demo 在 CPU 上以宽度 m=2048（论文 65,536，受 CPU 内存/时间限制，如实声明）
完整实现：符号量化三层网络、STE 全 batch 训练（式 3-4，mask 1{|w|<1}）、
高斯矩蒙特卡洛计算 K 与 G⁰、线性互补问题（LCP）求 c_K/c_G，
并与实测 T·L 对照。

环境：/usr/bin/python3（torch 2.8.0，CPU）。
"""
import itertools
import json
import math
import os
import time

import torch

torch.manual_seed(7)

WIDTH = 2048          # 论文用 65,536；CPU 限制下降到 2048
ETA = 0.1             # 论文图 3(a) 步长
S_MEASURE = (4.0, 8.0, 16.0)   # 累计步长测量点

# 论文 𝒳 / 𝒳′（式(1) 前），全标签 class 1
X = torch.tensor([[5.0, 0, 0], [0, 5.0, 0], [-5.0, -5.0, 1.0]])
XP = torch.tensor([[5.0, 0, -4.0], [0, 5.0, -4.0], [-5.0, -5.0, 1.0]])
PI = torch.tensor([1 / 3, 1 / 3, 1 / 3])


def sign(t):
    return torch.where(t >= 0, 1.0, -1.0)


def phi0(s):
    """标准正态密度在 0 处的值，尺度 s。"""
    return 1.0 / (math.sqrt(2 * math.pi) * s)


class BinNet:
    """三层符号量化网络（式 1）：U[m,3] → h; V[m,m] → t; A[m,2] → f。"""

    def __init__(self, m):
        self.m = m
        self.U = torch.randn(m, 3)
        self.Vsh = torch.randn(m, m)
        self.Ash = torch.randn(m, 2)

    def forward(self, Xs):
        V = sign(self.Vsh)
        A = sign(self.Ash)
        out = []
        for i in range(Xs.shape[0]):
            h = sign(self.U @ Xs[i])
            t = sign(V @ h / math.sqrt(self.m))
            f = A.T @ t / math.sqrt(self.m)
            out.append(f)
        return torch.stack(out)          # [N, 2]

    def ste_step(self, Xs, eta=ETA):
        """论文式(3)-(4)：全 batch STE 更新 + open mask 1{|w|<W_max}。"""
        V = sign(self.Vsh)
        A = sign(self.Ash)
        B = V.T @ A / math.sqrt(self.m)
        fs = self.forward(Xs)
        ps = torch.softmax(fs, dim=-1)   # [N,2]，标签全为 0 类
        # Δp^sig_i = η π_i (e_y − p_i)，e_y=(1,0)
        dps = eta * PI[:, None] * (torch.tensor([1.0, 0.0]) - ps)   # [N,2]
        hs = [sign(self.U @ Xs[i]) for i in range(Xs.shape[0])]
        ts = [sign(V @ h / math.sqrt(self.m)) for h in hs]
        # 式(4)
        dA = sum(ts[i][:, None] * dps[i][None, :] for i in range(3)) / math.sqrt(self.m)
        dV = sum((A @ dps[i])[:, None] * hs[i][None, :] for i in range(3)) / self.m
        dU = sum((B @ dps[i])[:, None] * Xs[i][None, :] for i in range(3)) / math.sqrt(self.m)
        self._apply(self.Ash, dA)
        self._apply(self.Vsh, dV)
        self._apply(self.U, dU)

    @staticmethod
    def _apply(w, dw):
        mask = (w.abs() < 1.0).float()   # open mask 1{|w|<1}
        w += dw * mask


def cross_entropy(fs):
    ps = torch.softmax(fs, dim=-1)
    # 标签全为 0 类：L = Σ π_i log(1 + exp(-(f0-f1)))
    mu = fs[:, 0] - fs[:, 1]
    return float((PI * torch.log1p(torch.exp(-mu))).sum())


# ---------------- 阈值核 K（式 5）与 Gram G⁰（式 6），高斯矩蒙特卡洛 ----------------
def gaussian_moments(Xs, n_mc=400_000):
    d = Xs.shape[1]
    G = torch.randn(n_mc, d)
    xi = sign(G @ Xs.T)                       # [mc, N] 第一层 codes
    Gamma = (xi.T @ xi) / n_mc                  # Γ_ij = E[ξ_i ξ_j]
    din = (G * xi[:, 0:1]).mean(0)              # 简化：对每列样本分别算
    din = torch.stack([(G * xi[:, i:i + 1]).mean(0) for i in range(Xs.shape[0])])  # [N, d]
    nu = 1.0                                    # E[Q(g)^2]=1（符号量化）
    cov = nu * Gamma
    Lc = torch.linalg.cholesky(cov + 1e-9 * torch.eye(len(Gamma)))
    Z = torch.randn(n_mc, len(Gamma)) @ Lc.T    # z ~ N(0, νΓ)
    qz = sign(Z)
    Lam = (qz.T @ qz) / n_mc                    # Λ_ij = E[Q(z_i)Q(z_j)]
    return Gamma, din, nu, Lam


def threshold_kernel(Xs):
    Gamma, din, nu, Lam = gaussian_moments(Xs)
    N = Xs.shape[0]
    rho = 2 * phi0(1.0)                          # 权重穿越密度（符号网格，阈值 0，跳跃 2）
    chi = torch.tensor([2 * phi0(math.sqrt(nu * Gamma[i, i])) for i in range(N)])
    K = torch.zeros(N, N)
    for i in range(N):
        for j in range(N):
            K[i, j] = (rho * Lam[i, j]
                       + chi[i] * nu * rho * Gamma[i, j]
                       + chi[i] * nu ** 2 * (din[i] @ Xs[j]))
    return K


def gram_matrix(Xs):
    """式(6)：G⁰_ij = p_w(Λ_ij + νΓ_ij + ν² x_iᵀx_j)，p_w=E[mask²]=P(|g|<1)。"""
    _, _, _, Lam = gaussian_moments(Xs)
    Gamma, _, nu, _ = gaussian_moments(Xs, n_mc=100_000)
    p_w = math.erf(1 / math.sqrt(2))
    N = Xs.shape[0]
    G = torch.zeros(N, N)
    for i in range(N):
        for j in range(N):
            G[i, j] = p_w * (Lam[i, j] + nu * Gamma[i, j] + nu ** 2 * float(Xs[i] @ Xs[j]))
    return G


def lcp_constant(M):
    """对两分类全同标签：P=2M，比较向量 3 个。枚举活跃集解 LCP（式 13）。"""
    P = 2 * M
    N = P.shape[0]
    best = None
    for r in range(1, N + 1):
        for S in itertools.combinations(range(N), r):
            S = list(S)
            qS = torch.linalg.solve(P[S][:, S], torch.ones(r))
            if (qS <= 0).any():
                continue
            q = torch.zeros(N)
            q[S] = qS
            rvec = P @ q - 1
            if (rvec < -1e-6).any():
                continue
            c = float(q.sum())
            if best is None or c < best:   # LCP 解唯一，此处取可行值
                best = c
    return best


def train_and_measure(Xs, tag):
    net = BinNet(WIDTH)
    traj = {}
    S = 0.0
    step = 0
    while S <= max(S_MEASURE):
        net.ste_step(Xs)
        S += ETA
        step += 1
        for target in S_MEASURE:
            if target not in traj and abs(S - target) < ETA / 2 + 1e-9:
                traj[target] = cross_entropy(net.forward(Xs))
    return traj, net


def main():
    t0 = time.time()
    out = {"width": WIDTH, "eta": ETA}

    for name, Xs in (("X", X), ("X'", XP)):
        K = threshold_kernel(Xs)
        G = gram_matrix(Xs)
        cK = lcp_constant(K)
        cG = lcp_constant(G)
        traj, _ = train_and_measure(Xs, name)
        row = {"c_K": cK, "c_G": cG,
               "measured": {str(s): round(traj[s], 4) for s in S_MEASURE},
               "T_x_L": {str(s): round((1 + s) * traj[s], 4) for s in S_MEASURE}}
        out[name] = row
        print(f"[{name}] c_K={cK}  c_G={cG}")
        for s in S_MEASURE:
            print(f"   S={s:<4} loss={traj[s]:.4f}  T·L={ (1+s)*traj[s]:.4f}")
        print(flush=True)

    p_w = math.erf(1 / math.sqrt(2))
    out["p_w"] = p_w
    out["rho"] = 2 * phi0(1.0)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "results.json"), "w"), ensure_ascii=False, indent=1)
    print(f"[done] {time.time()-t0:.0f}s")
    print("\n== 对照论文（宽 65,536 的理论值/实测） ==")
    print("X : c_K=2.06130  c_G=1.798   实测 S=16: loss 0.140 (T·L≈2.38)")
    print("X': 损失线性增长（Thm 3.1 iii）  c_G=0.15460（Gram 预测失败集更容易 ~11.6×）")


if __name__ == "__main__":
    main()
