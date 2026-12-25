#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.39875（QTT 压缩神经算子）核心机制。

论文核心：3D FNO 的谱权重随 Fourier 模数立方、通道宽度平方增长，主导模型大小；
用（量化）张量列分解压缩——STFNO-TT（普通 TT）41× 压缩且误差降 35%；
STFNO-QTT / ST-NO-QTT 最高 85× / 约 400× 压缩且仍优于平凡预报。

本 demo 在 CPU 上以合成 FNO 谱权重张量完整实现：
  1) TT 分解（TT-SVD）与普通 TT 重建（对照 STFNO-TT）；
  2) QTT：维度二进制展开 + TT 分解（STFNO-QTT 的核心）；
  3) 逐层参数量 / 压缩率 / 重建 NMSE 对比。
如实声明：论文用真实 3D NIMROD 数据与完整 STFNO 训练；本复现验证分解机制本身。
环境：/usr/bin/python3（torch 2.8.0，CPU）。
"""
import json
import math
import os

import torch

torch.manual_seed(0)


def tt_svd(t, ranks, eps=1e-6):
    """TT-SVD：张量 t（尺寸 n1..nd）分解为 cores；ranks 为中间 TT-秩。"""
    dims = t.shape
    d = len(dims)
    cores = []
    r_prev = 1
    mat = t.reshape(r_prev * dims[0], -1)
    r_left = ranks[0]
    u, s, vh = torch.linalg.svd(mat, full_matrices=False)
    r = min(r_left, s.shape[0])
    u, s, vh = u[:, :r], s[:r], vh[:r]
    cores.append(u.reshape(r_prev, dims[0], r))
    mat = torch.diag(s) @ vh
    r_prev = r
    for k in range(1, d - 1):
        r_next = ranks[k]
        mat = mat.reshape(r_prev * dims[k], -1)
        u, s, vh = torch.linalg.svd(mat, full_matrices=False)
        r = min(r_next, s.shape[0])
        u, s, vh = u[:, :r], s[:r], vh[:r]
        cores.append(u.reshape(r_prev, dims[k], r))
        mat = torch.diag(s) @ vh
        r_prev = r
    cores.append(mat.reshape(r_prev, dims[-1], 1))
    return cores


def tt_reconstruct(cores):
    t = cores[0]
    for c in cores[1:]:
        t = torch.einsum('...i,ijk->...jk', t, c)
    return t.squeeze(-1) if t.shape[-1] == 1 else t


def tt_nparams(cores):
    return sum(c.numel() for c in cores)


def qtt_decompose(t, max_rank):
    """QTT：把每个维度二进制展开（长度 L = log2 n），再做 TT 分解。"""
    dims = t.shape
    Ls = [int(math.log2(n)) for n in dims]
    assert all(2 ** L == n for n, L in zip(dims, Ls)), "QTT 需要 2 的幂维度"
    # 二进制展开：尺寸 2^L 的维度直接 reshape 成 L 个 2 维（QTT 标准 unfolding）
    out = t.reshape([2] * sum(Ls))
    ranks = [max_rank] * (sum(Ls) - 1)
    cores = tt_svd(out, ranks)
    return cores, out.shape


def qtt_reconstruct_to_dims(cores, dims):
    full = tt_reconstruct(cores)
    return full.reshape(*dims)


def nmse(a, b):
    return ((a - b) ** 2).mean() / (a ** 2).mean()


def main():
    # 合成 3D FNO 谱权重：维度 = (Fourier模数, Fourier模数, 通道) 的 3 维张量
    F, C = 16, 64
    t = torch.randn(F, F, C)
    # 加低秩+平滑结构模拟真实谱权重（真实谱权重有强相关性，可压缩）
    u = torch.randn(F, 6)
    v = torch.randn(F, 6)
    w = torch.randn(C, 6)
    core = torch.randn(6, 6, 6)
    t = torch.einsum('ai,bj,ck,ijk->abc', u, v, w, core) * 0.5 + 0.05 * torch.randn(F, F, C)
    n_full = t.numel()

    rows = [["方法", "参数量", "压缩率", "重建 NMSE"]]
    results = {}

    # 1) 普通 TT（对照 STFNO-TT）
    for R in (4, 8):
        cores = tt_svd(t, [R, R])
        rec = tt_reconstruct(cores)
        n = tt_nparams(cores)
        rows.append([f"TT rank={R}", n, f"{n_full/n:.1f}x", f"{nmse(t, rec):.5f}"])
        results[f"tt_r{R}"] = {"params": n, "ratio": n_full / n, "nmse": float(nmse(t, rec))}

    # 2) QTT（STFNO-QTT 核心：二进制展开 + TT）
    for R in (2, 4):
        cores, _ = qtt_decompose(t, R)
        rec = qtt_reconstruct_to_dims(cores, t.shape)
        n = tt_nparams(cores)
        rows.append([f"QTT rank={R}", n, f"{n_full/n:.1f}x", f"{nmse(t, rec):.5f}"])
        results[f"qtt_r{R}"] = {"params": n, "ratio": n_full / n, "nmse": float(nmse(t, rec))}

    # 3) 平凡预报基线（论文最低门槛）：预测 0（场不变 → 谱权重 0）
    rows.append(["平凡预报(=0)", 0, "inf", f"{nmse(t, torch.zeros_like(t)):.5f}"])
    results["trivial_nmse"] = float(nmse(t, torch.zeros_like(t)))

    out = {"tensor": [F, F, C], "n_full": n_full, "results": results}
    print("QTT 复现（合成 3D FNO 谱权重 %dx%dx%d，full params=%d）" % (F, F, C, n_full))
    w = [max(len(str(r[i])) for r in rows) for i in range(4)]
    for r in rows:
        print("  " + " | ".join(str(c).ljust(w[i]) for i, c in enumerate(r)))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "results.json"), "w"), ensure_ascii=False, indent=1)
    print("\n[done] 对照论文：STFNO-TT 41× 压缩误差降 35%；STFNO-QTT ~85×；ST-NO-QTT ~400×（均仍优于平凡预报）")


if __name__ == "__main__":
    main()
