#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""原型量化协议（arXiv 2612.20510）复现：每行 scale vs 每坐标 scale。

以 Qwen3-0.6B 的 embed_tokens [V, d] 为"原型表"等价物：
- row-scale: 每行一个 absmax scale（"每类一个 scale"协议）
- coord-scale: 每嵌入坐标一个 scale（全表共享 d 个 scale）
评测：L2 相对误差、平均余弦、合成类原型最近邻检索准确率、等存储预算容量对比。
"""
import os, sys, time
import torch
import torch.nn.functional as Fn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import get_model_and_tokenizer, report

torch.manual_seed(0)


def quant_row(E, bits):
    """每行一个 scale 的对称量化。E: [V, d]。"""
    qmax = 2 ** (bits - 1) - 1
    s = E.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    return (E / s).round().clamp(-qmax - 1, qmax) * s


def quant_coord(E, bits):
    """每坐标一个 scale 的对称量化（d 个 scale 全表共享）。"""
    qmax = 2 ** (bits - 1) - 1
    s = E.abs().amax(dim=0, keepdim=True).clamp_min(1e-8) / qmax
    return (E / s).round().clamp(-qmax - 1, qmax) * s


def synth_retrieval(E, Eq, n_cls=64, kmeans_it=20):
    """合成类原型检索：对 E 的随机子集 k-means 造类中心（FP），
    查询=各类成员，按量化表 Eq 最近邻分类。"""
    idx = torch.randperm(E.shape[0])[:n_cls * 8]
    X = E[idx]
    C = X[torch.randperm(X.shape[0])[:n_cls]].clone()
    for _ in range(kmeans_it):
        a = (X @ C.t()).argmax(1)
        for c in range(n_cls):
            m = a == c
            if m.any():
                C[c] = X[m].mean(0)
    correct = total = 0
    for i, x in enumerate(X):
        c_true = int((C - x).norm(dim=1).argmin())
        c_pred = int((Eq[idx[i]].unsqueeze(0) - C).norm(dim=1).argmin())
        correct += int(c_true == c_pred)
        total += 1
    return correct / total


def table_bytes(V, d, bits, protocol):
    if protocol == "row":
        scales = V * 2          # FP16 scale per row
    else:
        scales = d * 2          # FP16 scale per coordinate
    return V * d * bits // 8 + scales


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)

    E = model.get_input_embeddings().weight.detach().float()
    V, d = E.shape
    print(f"[table] embed_tokens [{V}, {d}]", flush=True)

    # ---- 能量分布（高能坐标机理检查） ----
    energy = E.pow(2).mean(0)
    top = int(energy.argmax())
    print(f"[energy] 最强坐标 dim={top}: 能量占比 {energy[top]/energy.sum()*100:.2f}%"
          f"  Top-8 占比 {energy.topk(8).values.sum()/energy.sum()*100:.2f}%"
          f"  能量变异系数 {float(energy.std()/energy.mean()):.2f}", flush=True)

    rows = [["bits", "协议", "相对L2误差", "平均余弦", "检索准确率"]]
    for bits in (2, 4):
        for tag, fn in (("row-scale(每类一个scale)", quant_row),
                        ("coord-scale(每坐标一个scale)", quant_coord)):
            Eq = fn(E, bits)
            rel = float((Eq - E).norm() / E.norm())
            cos = float(Fn.cosine_similarity(Eq, E, dim=1).mean())
            acc = synth_retrieval(E, Eq)
            print(f"[{bits}-bit {tag}] relL2={rel:.5f} cos={cos:.6f} acc={acc:.4f}", flush=True)
            rows.append([str(bits), tag, f"{rel:.5f}", f"{cos:.6f}", f"{acc:.4f}"])
    report("原型量化协议复现（Qwen3-0.6B embed_tokens）", rows)

    # ---- 等预算容量对比 ----
    print("\n[capacity] 512KB 预算下可承载目录规模（d=%d）:" % d, flush=True)
    cap_rows = [["bits", "协议", "512KB 可承载行数"]]
    for bits in (2, 4):
        for tag, proto in (("row-scale", "row"), ("coord-scale", "coord")):
            budget = 512 * 1024
            # rows = (budget - scale_bytes) / (d * bits / 8)
            if proto == "row":
                # V*(d*bits/8 + 2) <= budget
                Vmax = int(budget / (d * bits / 8 + 2))
            else:
                Vmax = int((budget - d * 2) / (d * bits / 8))
            cap_rows.append([str(bits), tag, str(Vmax)])
            print(f"  {bits}-bit {tag}: {Vmax} rows", flush=True)
    report("等存储预算容量对比", cap_rows)
    print("\n[done]", flush=True)


if __name__ == "__main__":
    main()
