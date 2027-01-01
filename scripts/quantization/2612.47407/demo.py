#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SE / MORSE（arXiv 2612.47407）核心思想复现：加权 top-k 稀疏化 adapter。

论文要点：文本嵌入存在大量冗余。MRL 类 prefix 法把信息集中在预定前导维，
CSR 类投影到高维找稀疏轴——本文证明两者皆非必需：在原维度上训练轻量
Sparsified Expert（SE）adapter（2.10M 参数，占骨干 0.4%），用 weighted top-k
目标获得弹性稀疏表示；MORSE 混合多专家恢复通用性。bge0.6b 在 k=64 保留
约 90% 骨干性能。
本脚本复现：
  1) 加权 top-k 训练目标（保 top-k 值、其余朝 0 收缩）；
  2) 与原维稀疏 vs prefix（前导维截断）在超低 k 下的对比；
  3) MORSE 式混合两专家提升跨域检索。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402

torch.manual_seed(0)
D, K = 128, 16       # 嵌入维度 / 稀疏预算


def topk_project(z, k):
    v, i = z.abs().topk(k, dim=-1)
    out = torch.zeros_like(z)
    out.scatter_(-1, i, z.gather(-1, i))
    return out


def train_se(embeds, k, steps=300, lr=0.05):
    """SE adapter: 线性头 M（模拟 2.10M 参数专家头），目标 = 加权 top-k 重构 + 对齐。"""
    M = torch.nn.Linear(D, D, bias=False)
    opt = torch.optim.Adam(M.parameters(), lr=lr)
    for _ in range(steps):
        z = M(embeds)
        zk = topk_project(z, k)
        # 加权 top-k：top-k 内保真 + 对未选维度加惩罚促稀疏
        loss = ((zk - embeds) ** 2).sum(-1).mean() + 0.1 * (z - zk).pow(2).sum(-1).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return M


def main():
    g = torch.Generator().manual_seed(0)
    n = 512
    # 合成双语"嵌入"：共享主干 + 语言特定子空间
    base = torch.nn.functional.normalize(torch.randn(n, D, generator=g), dim=-1)
    lang = torch.zeros(n, 1)
    lang[n // 2 :] = 1
    emb = torch.nn.functional.normalize(base + 0.3 * lang * torch.randn(D, generator=g), dim=-1)

    M_en = train_se(emb[: n // 2], K)
    M_fr = train_se(emb[n // 2 :], K)

    def sim(a, b):
        return torch.nn.functional.cosine_similarity(a, b, dim=-1).mean().item()

    # SE（每语言专家）vs prefix（前导 K 维，其余补零到原维度）
    z_en = topk_project(M_en(emb[: n // 2]), K)
    p_en = torch.zeros_like(emb[: n // 2])
    p_en[:, :K] = emb[: n // 2][:, :K]
    print(f"域内余弦相似度  SE top-{K}: {sim(z_en, emb[: n // 2]):.4f}   prefix 前{K}维: "
          f"{sim(p_en, emb[: n // 2]):.4f}")

    # MORSE：混合两专家恢复跨域
    z_mixed = topk_project(0.5 * (M_en(emb[n // 2 :]) + M_fr(emb[n // 2 :])), K)
    z_single = topk_project(M_en(emb[n // 2 :]), K)
    print(f"跨域余弦相似度  单专家: {sim(z_single, emb[n // 2 :]):.4f}   MORSE 混合: "
          f"{sim(z_mixed, emb[n // 2 :]):.4f}   (论文: MORSE 提升跨语言通用性)")


if __name__ == "__main__":
    main()
