#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TangentQuant (2612.32942) 复现：切线保持的权重量化（文本适配版小规模验证）。

论文核心（视频扩散）："量化动态，而非仅量化状态"——把相邻帧去噪响应之差
（离散时间切线）纳入校准目标，治闪烁与运动漂移。

本 demo 的文本适配：把"相邻帧"替换为"相邻 token"，把"去噪响应"替换为
"线性层输出隐状态"。校准目标从纯状态 MSE 扩展为 状态 + λ·切线 的加权 MSE：
  L = E_x||x(W-Q)^T||^2 + λ·E_x||Δx(W-Q)^T||^2,  Δx_t = x_t - x_{t-1}
用校准集搜索最优裁剪率（GPTQ-lite 风格），对照纯状态目标。
指标：PPL + 相邻差保真度（对 Δx 的输出相对误差）。
限制：CPU 小规模，仅 MLP down_proj 前 3 层；验证"切线项不损害 PPL、
      且显著降低相邻差误差"的趋势，而非论文 FVD/VBench 数字。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, iter_linear_layers, report)

DEVICE = "cpu"


@torch.no_grad()
def collect_inputs(model, tok, texts, layer_name, max_len=48):
    captured = {}

    def hook(m, inp, out):
        captured["x"] = inp[0].detach()

    target = dict(model.named_modules())[layer_name]
    h = target.register_forward_hook(hook)
    xs = []
    for t in texts:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        model(**enc)
        xs.append(captured["x"][0])
    h.remove()
    return torch.cat(xs, dim=0)


def tangent(x):
    """相邻位置差分（首位补零）。"""
    d = torch.zeros_like(x)
    d[1:] = x[1:] - x[:-1]
    return d


def quantize_with_objective(W, X, DX, bits, group_size=128, lam=0.0):
    """按 (状态 + lam*切线) 目标搜索组内裁剪率的 RTN。返回 (量化权重, 目标值)。"""
    qmax = 2 ** (bits - 1) - 1
    qmin = -(2 ** (bits - 1))
    orig = W.shape
    pad = (group_size - W.shape[1] % group_size) % group_size
    Wp = torch.nn.functional.pad(W, (0, pad))
    g = Wp.reshape(Wp.shape[0], -1, group_size)  # [out, ng, gs]
    # 校准信号同样分组
    def grp(M):
        Mp = torch.nn.functional.pad(M, (0, pad))
        return Mp.reshape(Mp.shape[0], -1, group_size)
    Xg = grp(X)   # [out? 不对——X 是 [T,in]，分组应沿 in 维]
    # 重新实现：X [T,in] -> [T, ng, gs]
    Xp = torch.nn.functional.pad(X, (0, pad))
    Tx = Xp.shape[0]
    Xg = Xp.reshape(Tx, -1, group_size)  # [T, ng, gs]
    Dp = torch.nn.functional.pad(DX, (0, pad))
    Dg = Dp.reshape(Dp.shape[0], -1, group_size)

    absmax = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / qmax  # [out,ng,1]
    best_scale = absmax.clone()
    best_obj = torch.full_like(absmax, float("inf"))
    for r in (1.0, 0.95, 0.9, 0.85, 0.8, 0.7):
        s = absmax * r
        q = (g / s).round().clamp(qmin, qmax) * s  # [out,ng,gs]
        # 状态误差: ||x(W-Q)^T||^2 = sum_out || sum_in x*(W-Q) ||^2
        # 对每组：误差_e = (x_g * (W_g - Q_g)) 对 gs 求和再平方，对 T、out 求和
        err_w = g - q  # [out,ng,gs]
        # 状态: sum_T (sum_gs Xg[T,ng,gs]*err_w[out,ng,gs])^2
        state = torch.einsum("tng,ong->tno", Xg, err_w).pow(2).sum(dim=(0, 2))  # [out,ng]
        if lam > 0:
            tang = torch.einsum("tng,ong->tno", Dg, err_w).pow(2).sum(dim=(0, 2))
        else:
            tang = torch.zeros_like(state)
        obj = state + lam * tang  # [out,ng]
        obj = obj.unsqueeze(-1)  # [out,ng,1]
        better = obj < best_obj
        best_scale = torch.where(better, s, best_scale)
        best_obj = torch.where(better, obj, best_obj)
    q = (g / best_scale).round().clamp(qmin, qmax) * best_scale
    q = q.reshape(g.shape[0], -1)[:, : orig[1]].reshape(orig)
    return q, best_obj.mean().item()


def tangent_fidelity(W, Q, DX):
    """相邻差输出相对误差 ||Δx(W-Q)^T|| / ||Δx W^T||。"""
    ref = DX @ W.T
    err = DX @ (W - Q).T
    return (err.norm() / ref.norm().clamp_min(1e-8)).item()


def main():
    t_start = time.time()
    torch.manual_seed(0)
    model, tok = get_model_and_tokenizer()
    ppl_fp = eval_perplexity(model, tok)
    print(f"[FP32 基准] PPL = {ppl_fp:.4f}")

    targets = [n for n, _ in iter_linear_layers(model) if n.endswith("down_proj")][:3]
    print(f"[目标层] {targets}")
    results = {"fp32_ppl": ppl_fp, "layers": {}}

    for bits in (3, 4):
        for lam in (0.0, 1.0):
            # 为每个 (bits, lam) 重新量化目标层
            model_q, _ = get_model_and_tokenizer()
            fid_list = []
            for name in targets:
                mod = dict(model_q.named_modules())[name]
                W = mod.weight.data.clone()
                X = collect_inputs(model, tok, CALIB_TEXTS[:10], name)
                DX = tangent(X)
                Q, _ = quantize_with_objective(W, X, DX, bits, lam=lam)
                mod.weight.data.copy_(Q)
                fid_list.append(tangent_fidelity(W.float(), Q.float(), DX))
            ppl = eval_perplexity(model_q, tok)
            del model_q
            key = f"W{bits}_lam{lam}"
            results["layers"][key] = {"ppl": ppl, "tan_fidelity": sum(fid_list)/len(fid_list)}
            print(f"  [{key}] PPL={ppl:.4f}  相邻差相对误差={results['layers'][key]['tan_fidelity']:.4f}", flush=True)

    rows = [["配置", "PPL", "相对FP32", "相邻差相对误差"]]
    for key in (f"W{b}_lam{l}" for b in (3, 4) for l in (0.0, 1.0)):
        v = results["layers"][key]
        rows.append([key, f"{v['ppl']:.4f}", f"{v['ppl']/ppl_fp:.3f}", f"{v['tan_fidelity']:.4f}"])
    report("TangentQuant 复现结果（文本适配版）", rows)
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("文本适配：切线=相邻token隐状态差；仅 down_proj 前3层；"
                       "λ 为切线项权重。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.32942/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
