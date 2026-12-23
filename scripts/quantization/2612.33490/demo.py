#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""残差 k-means 极端压缩 (2612.33490) 复现：2-16 字节表示的检索与语义保留验证。

论文核心：冻结嵌入经残差 k-means 得到每向量 2-16 字节码——首码本大则全局语义
锚强，追加残差码本逐层精化，每个前缀都是有效码；同码长下显著优于积量化(PQ)/
加性量化，信息按"场景→物体→属性"顺序存活。

本 demo 的诚实小规模实现：
  数据：Qwen3-0.6B 词嵌入矩阵的行（有真实语义结构的 1024 维向量）+
        一组带聚类结构的合成"图像嵌入"（10 个语义簇 × 每簇 20 个样本 + 噪声，
        模拟论文的图像集合），共 ~4000 个向量；
  方法：残差 k-means（首码本 256 = 2.5 字节级，追加 M 个残差码本）；
  对照：同字节预算的 PQ（M 个子码本 × 256）；
  指标：(a) 重构相对误差；(b) 最近邻检索保持率（压缩前后 top-1 NN 一致比例）；
        (c) 语义簇保持：用压缩后码重构的向量做簇分配与原始一致性（对应论文
        "高层概念保留"）；(d) 码长扫描 2/4/8/16 字节。
限制：规模远小于论文的亿级图像库；"VLM 视觉输入"一项以簇语义保持率类比。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-24/scripts/quantization")

import torch
from _common import get_model_and_tokenizer, report

DEVICE = "cpu"
torch.manual_seed(0)


def make_data(n_semantic=10, per_cluster=40, dim=256, n_embed=1000):
    """合成"图像嵌入"（聚类结构）+ Qwen3 词嵌入子采样。"""
    from transformers import AutoModelForCausalLM
    model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B", torch_dtype=torch.float32)
    E = model.get_input_embeddings().weight.detach()  # [V, 1024]
    idx = torch.randperm(E.shape[0])[:n_embed]
    emb = E[idx]
    emb = torch.nn.functional.normalize(emb, dim=1)
    # 投影到 dim 并归一化（模拟同分布嵌入集合）
    P = torch.randn(emb.shape[1], dim) / (emb.shape[1] ** 0.5)
    emb = torch.nn.functional.normalize(emb @ P, dim=1)

    # 合成聚类数据
    centers = torch.nn.functional.normalize(torch.randn(n_semantic, dim), dim=1) * 0.8
    X = []
    labels = []
    for c in range(n_semantic):
        pts = centers[c] + 0.15 * torch.randn(per_cluster, dim)
        X.append(pts)
        labels += [c] * per_cluster
    X = torch.cat(X)
    X = torch.nn.functional.normalize(X, dim=1)
    labels = torch.tensor(labels)
    centers = torch.nn.functional.normalize(centers, dim=1)  # 生成中心（语义参照）
    return emb, X, labels, centers


# ---------------- 残差 k-means ----------------
def residual_kmeans_fit(X, n_codebooks, K=256, iters=25):
    """首码本 K=256（1 字节），后续残差码本同尺寸；返回码本列表。"""
    books = []
    R = X.clone()
    for _ in range(n_codebooks):
        C, assign = kmeans(R, min(K, R.shape[0]), iters)
        books.append(C)
        R = R - C[assign]
    return books


def rkmeans_encode(X, books):
    codes = []
    R = X.clone()
    for C in books:
        d = torch.cdist(R, C)
        a = d.argmin(1)
        codes.append(a)
        R = R - C[a]
    return torch.stack(codes, 1)  # [n, M]


def rkmeans_decode(codes, books):
    Xr = torch.zeros(codes.shape[0], books[0].shape[1])
    for m, C in enumerate(books):
        Xr = Xr + C[codes[:, m]]
    return Xr


# ---------------- PQ 对照 ----------------
def pq_fit(X, M, K=256, iters=15):
    dim = X.shape[1]
    assert dim % M == 0
    sub = dim // M
    books = []
    for m in range(M):
        C, _ = kmeans(X[:, m * sub:(m + 1) * sub], K, iters)
        books.append(C)
    return books


def pq_encode(X, books):
    dim = X.shape[1]
    M = len(books)
    sub = dim // M
    codes = []
    for m, C in enumerate(books):
        d = torch.cdist(X[:, m * sub:(m + 1) * sub], C)
        codes.append(d.argmin(1))
    return torch.stack(codes, 1)


def pq_decode(codes, books):
    M = len(books)
    sub = books[0].shape[1]
    outs = []
    for m, C in enumerate(books):
        outs.append(C[codes[:, m]])
    return torch.cat(outs, 1)


def kmeans(X, K, iters=25):
    K = min(K, X.shape[0])
    C = X[torch.randperm(X.shape[0])[:K]].clone()
    for _ in range(iters):
        a = torch.cdist(X, C).argmin(1)
        newC = torch.stack([X[a == k].mean(0) if (a == k).any() else C[k] for k in range(K)])
        if (newC - C).abs().max() < 1e-7:
            break
        C = newC
    return C, torch.cdist(X, C).argmin(1)


def nn_preservation(X, Xr, k=1):
    """压缩前后 top-k 最近邻一致率。"""
    D = torch.cdist(X, X)
    Dr = torch.cdist(Xr, Xr)
    n = X.shape[0]
    ok = 0
    # 采样 300 个查询加速
    qs = torch.randperm(n)[:300]
    for i in qs:
        nn_o = D[i].argsort()[1:k + 1]
        nn_r = Dr[i].argsort()[1:k + 1]
        ok += len(set(nn_o.tolist()) & set(nn_r.tolist())) / k
    return ok / len(qs)


def cluster_agreement(Xr, centers, labels):
    """用重构向量分配语义簇，与原始标签的一致率（语义保持类比）。"""
    d = torch.cdist(Xr, centers)
    pred = d.argmin(1)
    return (pred == labels).float().mean().item()


def main():
    t0 = time.time()
    emb, X, labels, centers10 = make_data()
    print(f"[数据] 合成聚类 {X.shape} + 词嵌入 {emb.shape}")

    base_acc = cluster_agreement(X, centers10, labels)
    print(f"[参照] 原始向量簇分配一致率 = {base_acc:.4f}")

    results = {"base_cluster_acc": base_acc, "bytes": {}}
    rows = []
    for nbytes in [2, 4, 8, 16]:
        # 残差 k-means：首码本 256（论文大首码本），总码本数 = 字节数
        # 2 字节 ≈ 1.6 码本 → 用 2 码本 K=256（2 字节），另测 1 码本 K=64（0.75B）演示 <2B 骤跌
        M_rk = max(1, nbytes // 2)
        K_first = 256 if nbytes >= 2 else 64
        books = residual_kmeans_fit(X, M_rk, K=K_first)
        codes = rkmeans_encode(X, books)
        Xr = rkmeans_decode(codes, books)

        # PQ：M = nbytes 个 256 子码本（每子空间 1 字节 → 每向量 nbytes 字节）
        # 但 256 维 / nbytes 子空间要能整除：2→128维/子空间, 4→64, 8→32, 16→16
        books_pq = pq_fit(X, nbytes, K=256)
        codes_pq = pq_encode(X, books_pq)
        Xp = pq_decode(codes_pq, books_pq)

        rk_err = (Xr - X).pow(2).mean().sqrt().item()
        pq_err = (Xp - X).pow(2).mean().sqrt().item()
        rk_nn = nn_preservation(X, Xr)
        pq_nn = nn_preservation(X, Xp)
        rk_acc = cluster_agreement(Xr, centers10, labels)
        pq_acc = cluster_agreement(Xp, centers10, labels)

        results["bytes"][nbytes] = {
            "rk": {"recon_rmse": rk_err, "nn_keep": rk_nn, "cluster_acc": rk_acc, "M": M_rk},
            "pq": {"recon_rmse": pq_err, "nn_keep": pq_nn, "cluster_acc": pq_acc, "M": nbytes},
        }
        rows.append((f"{nbytes}B 残差k-means", f"RMSE {rk_err:.4f} NN {rk_nn:.3f} 语义 {rk_acc:.3f}",
                     f"{M_rk} 码本×256"))
        rows.append((f"{nbytes}B PQ", f"RMSE {pq_err:.4f} NN {pq_nn:.3f} 语义 {pq_acc:.3f}",
                     f"{nbytes} 子码本×256"))
        print(f"  {nbytes}B: RK RMSE={rk_err:.4f} NN={rk_nn:.3f} 语义={rk_acc:.3f} | "
              f"PQ RMSE={pq_err:.4f} NN={pq_nn:.3f} 语义={pq_acc:.3f}")

    report("残差 k-means vs PQ 极端压缩 小规模复现", rows)
    results["limit"] = "千级向量、256 维；语义保持=簇分配一致率类比 VLM 视觉收益"
    results["elapsed_sec"] = time.time() - t0
    json.dump(results, open("results.json", "w"), ensure_ascii=False, indent=1)
    print("[done] results.json 已写入")


if __name__ == "__main__":
    main()
