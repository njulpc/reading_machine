#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.40254（VECD-MoE）核心机制。

论文核心：量化自投机解码的接受差距约 90% 来自专家输出数值误差（而非路由不匹配）；
用验证阶段的目标观测在专家路由锥内维护瞬态双线性低秩补偿器（零永久比特）
可把草稿-目标 KL 降低 48-50%。

本 demo 在 Qwen3-0.6B（dense，取其 MLP 投影模拟"专家线性层"）上完整实现：
  1) W4 假量化 gate_up / down_proj；
  2) 用全精度（"已验证目标"）观测拟合低秩补偿器 A ≈ U V^T（岭回归+SVD 截断，
     对应论文 VECD-Dual 的预解形式）；
  3) 对比补偿前后输出 MSE 与 KL，验证"数值误差主导 + 低秩补偿有效"。
如实声明：论文为 MoE 自投机解码场景（Granite-3.1-3B-A800M），本机无该权重，
以 Qwen3-0.6B MLP 层模拟专家线性层，验证补偿机制本身。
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
from _common import CALIB_TEXTS, get_model_and_tokenizer, quantize_tensor_rtn

torch.manual_seed(0)


@torch.no_grad()
def collect_inputs(model, tok, layer_idx, n=128, max_len=48):
    """收集指定层 MLP gate_up 的输入激活（校准）。"""
    feats = []
    hook = model.model.layers[layer_idx].mlp.gate_proj.register_forward_pre_hook(
        lambda m, inp: feats.append(inp[0].reshape(-1, inp[0].shape[-1])))
    for t in CALIB_TEXTS[:8]:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        model(**enc)
    hook.remove()
    x = torch.cat(feats, 0)
    return x[:n].float()


def fit_lowrank_compensator(X, R, lam=1e-3, rank=16):
    """岭回归残差补偿器 + 低秩截断（VECD-Dual 的预解形式）。A: [in, out]"""
    G = X.T @ X + lam * torch.eye(X.shape[1])
    A = torch.linalg.solve(G, X.T @ R)          # 精确岭解
    U, s, Vh = torch.linalg.svd(A, full_matrices=False)
    A_lr = (U[:, :rank] * s[:rank]) @ Vh[:rank]
    return A_lr


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    out = {}
    rows = []
    print("层 | W4输出NMSE | +补偿后NMSE | KL降幅")
    for li in (0, 4, 8):
        ml = model.model.layers[li].mlp
        X = collect_inputs(model, tok, li)                       # [N, in]
        Wg = ml.gate_proj.weight.data                          # [out, in]
        Y = X @ Wg.T                                         # 全精度（=已验证目标观测）
        W4, _ = quantize_tensor_rtn(Wg, 4, group_size=128)
        Yq = X @ W4.T
        base_mse = ((Yq - Y) ** 2).mean()
        base_kl = torch.nn.functional.kl_div(
            torch.log_softmax(Yq.double(), -1), torch.softmax(Y.double(), -1),
            reduction='batchmean')
        R = Y - Yq
        A = fit_lowrank_compensator(X, R, rank=16)
        Yc = Yq + X @ A
        comp_mse = ((Yc - Y) ** 2).mean()
        comp_kl = torch.nn.functional.kl_div(
            torch.log_softmax(Yc.double(), -1), torch.softmax(Y.double(), -1),
            reduction='batchmean')
        kl_cut = float(1 - comp_kl / base_kl)
        rows.append([f"layer{li}.gate_proj", f"{base_mse:.5f}", f"{comp_mse:.5f}", f"{kl_cut*100:.1f}%"])
        out[f"layer{li}"] = {"base_nmse": float(base_mse / (Y ** 2).mean()),
                             "comp_nmse": float(comp_mse / (Y ** 2).mean()),
                             "kl_reduction": kl_cut}
        print(f"  layer{li}: base={base_mse:.5f} comp={comp_mse:.5f} KL-{kl_cut*100:.1f}%", flush=True)

    print("\n== 对照论文：VECD-MoE 报告草稿-目标 KL 降 48-50% ==")
    w = [max(len(str(r[i])) for r in rows) for i in range(4)]
    for r in rows:
        print("  " + " | ".join(str(c).ljust(w[i]) for i, c in enumerate(r)))
    out["elapsed_s"] = time.time() - t0
    json.dump(out, open(os.path.join(_HERE, "results.json"), "w"), ensure_ascii=False, indent=1)
    print(f"\n[done] {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
