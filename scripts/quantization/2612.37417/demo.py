#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2PTC (2612.37417) 复现：两遍轨迹校准的码本失配验证。

论文核心：GPTQ/LDLQ 学到的逐行码本拟合的是"引擎出发时的静态权重"，但引擎
实际舍入的是被先前各列补偿逐步偏移的"轨迹"值；2PTC = 先跑一遍引擎记录轨迹、
在轨迹上重拟合码本、再用重拟合网格重跑同一引擎，推理/存储零变化。

本 demo 在 Qwen3-0.6B 上的诚实小规模实现（前 6 个 Linear 层，W2/W3）：
  1. 校准：hook 采集逐层输入，H = X X^T / n；
  2. 逐行码本 = 逐行对称缩放（网格搜索 MSE 最优裁剪率）；
  3. 引擎 = 标准 GPTQ（Cholesky 逆 + 顺序舍入 + 列补偿），可记录轨迹；
  4. 三种配置对照：
     (a) RTN + 静态码本（无补偿）；
     (b) GPTQ + 静态码本（论文批评的失配）；
     (c) GPTQ + 轨迹码本（2PTC：轨迹上重拟合逐行缩放）。
指标：层输出相对误差 + 整模型困惑度。
限制：码本简化为逐行缩放（论文为通用码本）；层数与校准集小规模。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-24/scripts/quantization")

import torch
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, iter_linear_layers, report)

DEVICE = "cpu"


# ---------------- 逐行码本（网格搜索最优缩放） ----------------
def fit_row_codebook(W_target, bits):
    """对 W_target [out, in] 拟合逐行对称缩放码本（16 个候选裁剪率）。

    返回编码函数 encode(w) -> w_q（用拟合的逐行缩放舍入）。
    """
    qmax = 2 ** (bits - 1) - 1
    qmin = -(2 ** (bits - 1))
    absmax = W_target.abs().amax(dim=1, keepdim=True).clamp_min(1e-8)
    cands = torch.linspace(0.5, 1.0, 16, device=W_target.device)
    best_scale, best_err = None, None
    for c in cands:
        s = absmax * c / qmax
        q = (W_target / s).round().clamp(qmin, qmax) * s
        err = (q - W_target).pow(2).sum(dim=1, keepdim=True)
        if best_err is None:
            best_scale, best_err = s, err
        else:
            m = err < best_err
            best_scale = torch.where(m, s, best_scale)
            best_err = torch.where(m, err, best_err)

    def encode(w):
        return (w / best_scale).round().clamp(qmin, qmax) * best_scale

    return encode


# ---------------- GPTQ 引擎（可记录轨迹） ----------------
def gptq_engine(W, H, encode, record_trajectory=False):
    """标准 GPTQ：Cholesky 逆 Hessian，逐列舍入 + 误差补偿。

    W: [out, in]; H: [in, in]（校准输入二阶矩）。
    返回 (W_q, trajectory)；trajectory[j] = 第 j 列被舍入时的实际值 [out]。
    """
    W = W.clone().double()
    H = H.clone().double()
    dead = H.diagonal() <= 0
    H[dead, dead] = 1.0
    W[:, dead] = 0
    damp = 0.01 * H.diagonal().mean()
    H.view(-1)[:: H.shape[0] + 1] += damp
    L = torch.linalg.cholesky(H)
    Hinv = torch.cholesky_inverse(L)
    Hinv = torch.triu(Hinv)
    n = W.shape[1]
    Q = torch.zeros_like(W)
    traj = [] if record_trajectory else None
    for j in range(n):
        w = W[:, j]
        q = encode(w.unsqueeze(1)).squeeze(1).double()
        err = (w - q) / Hinv[j, j]
        W[:, j:] -= err.unsqueeze(1) * Hinv[j, j:].unsqueeze(0)
        Q[:, j] = q
        if record_trajectory:
            traj.append(w.clone())
    return Q.float(), traj


@torch.no_grad()
def calib_hessians(model, tok, texts, n_layers=6, max_len=48):
    """采集前 n_layers 个 Linear 的输入二阶矩 H = X X^T / n。"""
    named = [(n, m) for n, m in iter_linear_layers(model)][:n_layers]
    Hs = {n: None for n, _ in named}
    handles = []

    def mk(name):
        def hook(m, inp, out):
            x = inp[0].detach().float()          # [B, T, in]
            x2 = x.reshape(-1, x.shape[-1])
            h = x2.T @ x2 / x2.shape[0]
            Hs[name] = h if Hs[name] is None else Hs[name] + h
        return hook

    for n, m in named:
        handles.append(m.register_forward_hook(mk(n)))
    for t in texts[:8]:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        model(**enc)
    for h in handles:
        h.remove()
    return named, Hs


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    ppl_fp32 = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    print(f"[FP32 基准] PPL = {ppl_fp32:.4f}")

    named, Hs = calib_hessians(model, tok, CALIB_TEXTS, n_layers=6)
    print(f"[校准] 采集 {len(named)} 层 Hessian")

    saved = {n: m.weight.data.clone() for n, m in named}
    results = {"model": "Qwen/Qwen3-0.6B", "fp32_ppl": ppl_fp32, "configs": {}}

    for bits in [3, 2]:
        qmax = 2 ** (bits - 1) - 1
        rows = []
        layer_errs = {"rtn": [], "gptq_static": [], "gptq_2ptc": []}
        # 先全部分析，再统一替换权重评估困惑度
        quant = {}
        traj_shifts = []
        for n, m in named:
            W = saved[n].double()
            H = Hs[n].double()
            # (a) RTN + 静态码本
            enc_static = fit_row_codebook(W.float(), bits)
            q_rtn = enc_static(W.float())
            # (b) GPTQ + 静态码本
            q_gptq_s, _ = gptq_engine(W.float(), H.float(), enc_static)
            # (c) 2PTC：第一遍记录轨迹，轨迹上重拟合码本，重跑
            _, traj = gptq_engine(W.float(), H.float(), enc_static, record_trajectory=True)
            T = torch.stack(traj, dim=1)  # [out, in] 轨迹矩阵
            traj_shift = ((T.double() - W).norm() / W.norm()).item()  # 论文机制核验
            enc_traj = fit_row_codebook(T.float(), bits)
            q_2ptc, _ = gptq_engine(W.float(), H.float(), enc_traj)
            traj_shifts.append(traj_shift)
            quant[n] = (q_rtn, q_gptq_s, q_2ptc)
            for k, q in zip(layer_errs.keys(), quant[n]):
                layer_errs[k].append(((q.double() - W).norm() / W.norm()).item())

        ppls = {}
        for cfg_i, cfg in enumerate(["rtn", "gptq_static", "gptq_2ptc"]):
            named_d = dict(named)
            for n, m in named:
                m.weight.data = quant[n][cfg_i].float()
            ppls[cfg] = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
            print(f"  W{bits} {cfg}: PPL={ppls[cfg]:.3f} "
                  f"层均相对误差={sum(layer_errs[cfg])/len(layer_errs[cfg]):.5f}")
        for n, m in named:
            m.weight.data = saved[n]
        results["configs"][f"W{bits}"] = {
            "ppl": ppls,
            "layer_rel_err": {k: sum(v) / len(v) for k, v in layer_errs.items()},
            "mean_trajectory_shift": sum(traj_shifts) / len(traj_shifts),
        }
        print(f"  [机制核验] W{bits} 轨迹平均相对偏移 = "
              f"{results['configs'][f'W{bits}']['mean_trajectory_shift']:.5f}")
        rows = [("FP32 基准", f"{ppl_fp32:.3f}", "-")]
        for cfg, label in [("rtn", f"W{bits} RTN+静态码本"),
                           ("gptq_static", f"W{bits} GPTQ+静态码本(失配)"),
                           ("gptq_2ptc", f"W{bits} GPTQ+轨迹码本(2PTC)")]:
            rows.append((label, f"{ppls[cfg]:.3f}",
                         f"层均误差 {results['configs'][f'W{bits}']['layer_rel_err'][cfg]:.5f}"))
        report(f"2PTC 两遍轨迹校准 小规模复现（W{bits}，前 6 层）", rows)

    results["limit"] = "码本=逐行缩放；前 6 层；校准 8 条短文本；GPTQ 为全量 Cholesky 实现"
    results["elapsed_sec"] = time.time() - t0
    json.dump(results, open("results.json", "w"), ensure_ascii=False, indent=1)
    print("[done] results.json 已写入")


if __name__ == "__main__":
    main()
