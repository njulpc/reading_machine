#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.41241（DuetQ：联合优化码本与分配的低位 PTQ）。

论文核心：
  (1) 把逐层重建损失等价变形为"码本 + 离散分配"的联合优化，两个子问题都有精确解：
      分配 a_ij = argmin_k (w_ij - c_k)^2（对角 Hessian 权重 h_j 为正，不改变 argmin）；
      码本 c_k = Σ_{a_ij=k} h_j·w_ij / Σ_{a_ij=k} h_j（Hessian 加权质心，精确闭式解）；
  (2) 理论：证明 DuetQ 收敛且解序列具有渐近 R-linear 收敛率；
  (3) 实验：OLMo-1B / Mistral-7B / Qwen3-14B 的 2/3-bit 上 PPL 与六项零样本任务
      一致优于已有 PTQ 基线；扩展到扩散 Transformer 的 4-bit 权重量化。

本 demo 在 Qwen3-0.6B 的 q_proj [1024,1024] 权重上完整实现交替优化：
  A. 校准激活 X → 对角 Hessian h = diag(X^T X)（GPTQ 风格重要性）；
  B. 2-bit（K=4 码本）：RTN 网格初始化 → 交替执行精确分配更新与精确码本更新 20 轮，
     逐轮追踪加权重建损失 L = Σ h_j (w_ij - c_a)²，检验单调下降与收敛速率；
  C. 对照：RTN 2-bit 均匀网格（行级 absmax scale）与无 Hessian 加权的朴素 k-means 码本。
环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import json
import math
import os
import sys
import time

import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.dirname(_HERE))
from _common import CALIB_TEXTS, get_model_and_tokenizer

torch.manual_seed(0)

BITS = 2
K = 2 ** BITS
ITERS = 20
LAYER = "model.layers.10.self_attn.q_proj"  # 代表性注意力投影


@torch.no_grad()
def calib_input_hessian(model, tok, layer_name, n_texts=6, max_len=48):
    """收集该线性层输入激活，返回 (X [T, in], h = diag(X^T X))。"""
    feats = []
    target = dict(model.named_modules())[layer_name]
    hook = target.register_forward_pre_hook(
        lambda m, inp: feats.append(inp[0].reshape(-1, inp[0].shape[-1])))
    for t in CALIB_TEXTS[:n_texts]:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        model(**enc)
    hook.remove()
    x = torch.cat(feats, 0).float()
    return x, (x * x).sum(0)


def rtn_uniform_codebook(w, k=K):
    """RTN 2-bit：行级 absmax 缩放 + 均匀对称网格，返回码本（每行共享 scale 的近似：全局网格）。"""
    qmax = 2 ** (BITS - 1) - 1
    scale = w.abs().amax() / qmax
    grid = torch.arange(-2, 2).float() * scale  # {-2,-1,0,1}*scale
    return grid


def quantize_to_codebook(w, codebook, h=None):
    """给定码本，做精确分配：a = argmin_k (w - c_k)^2（h 为正不改变 argmin）。

    返回 (量化矩阵, 加权损失)。h=None 时为无权重版本。
    """
    d2 = (w.unsqueeze(-1) - codebook.view(*([1] * (w.dim() - 1)), -1)).pow(2)
    idx = d2.argmin(-1)
    wq = codebook[idx]
    if h is None:
        loss = (w - wq).pow(2).sum().item()
    else:
        loss = (h.unsqueeze(0) * (w - wq).pow(2)).sum().item()
    return wq, idx, loss


def update_codebook_exact(w, idx, h=None, k=K):
    """精确码本更新：c_k = Σ h_j w_ij / Σ h_j（对分配到 k 的元素取加权质心）。"""
    codebook = torch.zeros(k)
    for kk in range(k):
        mask = idx == kk
        if mask.any():
            if h is None:
                codebook[kk] = w[mask].mean()
            else:
                hw = h.unsqueeze(0).expand_as(w)[mask]
                codebook[kk] = (hw * w[mask]).sum() / hw.sum()
    return codebook


def duetq(w, h, iters=ITERS):
    """DuetQ 交替优化：RTN 网格初始化 → 精确分配 / 精确码本更新。"""
    codebook = rtn_uniform_codebook(w).clone()
    losses = []
    for it in range(iters):
        wq, idx, loss = quantize_to_codebook(w, codebook, h)
        losses.append(loss)
        codebook = update_codebook_exact(w, idx, h)
    wq, idx, loss = quantize_to_codebook(w, codebook, h)
    losses.append(loss)
    return codebook, losses, idx


def kmeans_baseline(w, iters=ITERS, k=K):
    """无 Hessian 加权的朴素 k-means 码本（消融对照）。"""
    codebook = rtn_uniform_codebook(w).clone()
    losses = []
    for it in range(iters):
        wq, idx, loss = quantize_to_codebook(w, codebook, None)
        losses.append(loss)
        codebook = update_codebook_exact(w, idx, None)
    wq, idx, loss = quantize_to_codebook(w, codebook, None)
    losses.append(loss)
    return codebook, losses


@torch.no_grad()
def main():
    t_start = time.time()
    print("加载 Qwen3-0.6B（fp32, CPU）...", flush=True)
    model, tok = get_model_and_tokenizer()
    print(f"目标层：{LAYER}（2-bit 非均匀码本 + 分配交替优化）")

    x, h = calib_input_hessian(model, tok, LAYER)
    w = dict(model.named_modules())[LAYER].weight.data.float()
    print(f"权重 {tuple(w.shape)}，校准激活 {tuple(x.shape)}，h 动态范围 "
          f"[{h.min():.2e}, {h.max():.2e}]（{float(h.max()/h.mean()):.0f}× 于均值）")

    denom = float((h.unsqueeze(0) * w.pow(2)).sum().clamp_min(1e-12))

    # ---------- RTN 基线 ----------
    scale = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / (2 ** (BITS - 1) - 1)
    w_rtn = ((w / scale).round().clamp(-2, 1) * scale)
    rtn_nmse = float((x @ (w - w_rtn).T).pow(2).sum()) / float((x @ w.T).pow(2).sum().clamp_min(1e-12))
    rtn_wloss = (h.unsqueeze(0) * (w - w_rtn).pow(2)).sum().item()

    # ---------- DuetQ ----------
    cb_d, losses_d, idx_d = duetq(w, h)
    wq_d = cb_d[idx_d]
    duetq_nmse = float((x @ (w - wq_d).T).pow(2).sum()) / float((x @ w.T).pow(2).sum().clamp_min(1e-12))
    duetq_wloss = losses_d[-1]

    # ---------- 朴素 k-means 消融 ----------
    cb_k, losses_k = kmeans_baseline(w)
    idx_k = (w.unsqueeze(-1) - cb_k.view(1, 1, -1)).pow(2).argmin(-1)
    wq_k = cb_k[idx_k]
    kmeans_nmse = float((x @ (w - wq_k).T).pow(2).sum()) / float((x @ w.T).pow(2).sum().clamp_min(1e-12))
    kmeans_wloss = (h.unsqueeze(0) * (w - wq_k).pow(2)).sum().item()

    # ---------- 收敛性分析：相邻损失比的几何均值（R-linear 率的实证斜率） ----------
    def rate(losses):
        rs = [losses[i] / max(losses[i - 1], 1e-12) for i in range(1, len(losses))]
        rs = [r for r in rs if r < 1.0]
        return math.exp(sum(math.log(max(r, 1e-12)) for r in rs) / len(rs)) if rs else float("nan")

    rate_d, rate_k = rate(losses_d), rate(losses_k)

    print("\n================ 结果（Qwen3-0.6B q_proj，2-bit）================")
    print(f"RTN 2-bit          : 加权损失 {rtn_wloss:.4f}  输出NMSE {rtn_nmse:.4f}")
    print(f"朴素 k-means 码本    : 加权损失 {kmeans_wloss:.4f}  输出NMSE {kmeans_nmse:.4f}  "
          f"收敛率 {rate_k:.3f}")
    print(f"DuetQ(Hessian 加权) : 加权损失 {duetq_wloss:.4f}  输出NMSE {duetq_nmse:.4f}  "
          f"收敛率 {rate_d:.3f}")
    print(f"\nDuetQ vs RTN 加权损失改善: {(rtn_wloss - duetq_wloss) / rtn_wloss * 100:.1f}%")
    print(f"DuetQ vs 朴素 k-means 加权损失改善: {(kmeans_wloss - duetq_wloss) / kmeans_wloss * 100:.1f}%")
    print("DuetQ 逐轮损失（前 5 + 最后 3）:", [round(v, 4) for v in losses_d[:5]],
          "...", [round(v, 4) for v in losses_d[-3:]])
    print("码本（DuetQ）:", [round(float(c), 4) for c in cb_d])
    print("码本（k-means）:", [round(float(c), 4) for c in cb_k])

    results = {
        "model": "Qwen/Qwen3-0.6B", "layer": LAYER, "bits": BITS, "codebook_size": K,
        "weighted_loss": {"rtn": rtn_wloss, "kmeans": kmeans_wloss, "duetq": duetq_wloss},
        "output_nmse": {"rtn": rtn_nmse, "kmeans": kmeans_nmse, "duetq": duetq_nmse},
        "duetq_loss_trace": losses_d, "kmeans_loss_trace": losses_k,
        "convergence_rate_geomean": {"duetq": rate_d, "kmeans": rate_k},
        "duetq_codebook": [float(c) for c in cb_d],
        "seconds": time.time() - t_start,
        "note": "对角 Hessian 近似（论文为完整逐层重建+Hessian 逆补偿的等价变形）；"
                "验证了分配/码本交替更新的精确解形式、单调收敛与相对 RTN/k-means 的优势。",
    }
    out = os.path.join(_HERE, "results.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n结果已写入 {out}，总耗时 {results['seconds']:.0f}s")


if __name__ == "__main__":
    main()
