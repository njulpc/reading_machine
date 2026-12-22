#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KeyWi (2612.31856) 复现：量化 KV cache 读取的 logit 误差区间证书。

论文核心：沿 prefill query 选定方向存带符号系数，分别界定"舍入"与"省略"
分量，得到对任意当前 query 成立的 logit 误差区间；证书越紧，认证的量化
读取越多、原始 KV 取回越少。

本 demo 的诚实小规模实现（单层注意力机制级验证）：
  1. 从 Qwen3-0.6B 抽一个注意力层，取真实 K/V 缓存（量化到 INT4/FP4 网格）；
  2. 实现证书：对每个 key，用 prefill query 协方差的主方向系数，
     分别给出"舍入界"与"省略界"，合成 logit 误差区间；
  3. 扫描容差 tau：统计被认证的读取比例、对应的实际最大 logit 误差，
     并与 band-norm witness（基线：||q||·||ΔK||）对比。
指标：认证读取比例 vs tau 曲线、实际最大误差 vs 证书上界（检验证书有效性）。
限制：单层、短上下文（CPU 约束）；证书为实数算术（与论文一致，未建模
      浮点实现误差）；验证"证书有效且比 band-norm 更紧"的趋势。
"""
import json
import math
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
import torch.nn.functional as F
from _common import CALIB_TEXTS, get_model_and_tokenizer, report


@torch.no_grad()
def get_kv_cache(model, tok, texts, layer_idx=0, max_len=48):
    """取第 layer_idx 层的真实 K,V（self-attention），在短上下文上。"""
    layer = model.model.layers[layer_idx].self_attn
    captured = {}

    def hook(m, inp, out):
        # out 为 (attn_output, ...) 或张量；改用 k_proj/v_proj hook
        pass

    # 直接对 k_proj/v_proj 挂钩
    def mk(name):
        def hk(m, inp, out):
            captured[name] = out.detach()
        return hk

    hk1 = layer.k_proj.register_forward_hook(mk("k"))
    hk2 = layer.v_proj.register_forward_hook(mk("v"))
    for t in texts:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        model(**enc)
    hk1.remove()
    hk2.remove()
    # captured k/v: [B=1, T, (n_kv*head)]
    K = captured["k"][0]  # [T, kv_dim]
    V = captured["v"][0]
    return K.float(), V.float()


def quantize_kv(K, bits=4, group=64, clip_ratio=1.0):
    """INT 量化 K（按输入维分组），返回 (K_q, scale)。"""
    qmax = 2 ** (bits - 1) - 1
    qmin = -(2 ** (bits - 1))
    orig = K.shape
    pad = (group - K.shape[1] % group) % group
    Kp = F.pad(K, (0, pad))
    g = Kp.reshape(Kp.shape[0], -1, group)
    s = g.abs().amax(-1, keepdim=True).clamp_min(1e-8) / qmax * clip_ratio
    q = (g / s).round().clamp(qmin, qmax) * s
    q = q.reshape(g.shape[0], -1)[:, : orig[1]].reshape(orig)
    return q, s


def cert_logit_error(K, K_q, q_cur, directions, round_coeff, omit_coeff, tau_omit):
    """KeyWi 风格的 logit 误差区间。

    对单个 query q_cur 与 key k：
      注意力 logit = q_cur · k。量化后 Δlogit = q_cur · (k - k_q)。
    论文思路：把 q 分解到 prefill 主方向 directions（[r, d]）上：
      q_cur = sum_j alpha_j d_j + e,  e 为残差。
    界：|Δlogit| <= sum_j |alpha_j| * round_coeff_j   （舍入界，沿主方向预存）
                                       + ||e|| * omit_coeff            （省略界）
    返回 (上界, 认证通过?=上界<=tau)。
    """
    alpha = directions @ q_cur  # [r]
    bound_dir = (alpha.abs() * round_coeff).sum()
    e = q_cur - directions.T @ alpha
    bound_omit = e.norm() * omit_coeff
    return bound_dir + bound_omit


def main():
    t_start = time.time()
    torch.manual_seed(0)
    model, tok = get_model_and_tokenizer()

    K, V = get_kv_cache(model, tok, CALIB_TEXTS[:6], layer_idx=0)
    T, d = K.shape
    print(f"[KV] shape=({T},{d})")

    # 量化 K（4-bit）
    bits = 4
    K_q, _ = quantize_kv(K, bits=bits)
    err = (K - K_q).norm() / K.norm()
    print(f"[量化] INT{bits} K 相对误差 {err.item():.4f}")

    # 构建证书：prefill 主方向 = K 协方差前 r 个特征向量
    r = 8
    Kc = K - K.mean(0, keepdim=True)
    U, S, V = torch.pca_lowrank(Kc, q=r)  # U[T,r], V[d,r]
    directions = V.T.contiguous()  # [r, d] 主方向
    directions = directions / directions.norm(dim=1, keepdim=True).clamp_min(1e-8)
    # 逐 key 的舍入系数：|d_j · Δk_i|（[r, T]，比全局 max 更紧，对应论文逐 key 证书）
    dK = (K - K_q)  # [T,d]
    round_coeff = (directions @ dK.T).abs()  # [r, T]

    # 扫描 tau：认证读取比例
    taus = [0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0]
    results = {"bits": bits, "T": T, "d": d, "r": r, "tau_scan": {}}
    rows = [["tau", "KeyWi 认证比例", "实际最大|Δlogit|", "证书上界(最大)", "band-norm 认证比例"]]

    max_logit_err = 0.0
    for tau in taus:
        n_cert = 0
        n_band = 0
        max_cert = 0.0
        max_act = 0.0
        for i in range(T):
            q_cur = K[i]  # 用 prefill 内 query 近似（self-attn 同源）
            # KeyWi 逐 key 证书：Σ_j |α_j|·|d_j·Δk_i| + ||e||·||Δk_i||
            alpha = directions @ q_cur
            bound_dir = (alpha.abs() * round_coeff[:, i]).sum()
            e = q_cur - directions.T @ alpha
            ub = (bound_dir + e.norm() * dK[i].norm()).item()
            max_cert = max(max_cert, ub)
            act = (q_cur @ (K[i] - K_q[i])).abs().item()
            max_act = max(max_act, act)
            if ub <= tau:
                n_cert += 1
            # band-norm: ||q||*||ΔK||
            bn = q_cur.norm() * (K[i] - K_q[i]).norm()
            if bn.item() <= tau:
                n_band += 1
        results["tau_scan"][tau] = {
            "certified_frac": n_cert / T,
            "band_frac": n_band / T,
            "max_actual_logit_err": max_act,
            "max_cert_bound": max_cert,
        }
        rows.append([f"{tau}", f"{n_cert/T:.3f}", f"{max_act:.3f}", f"{max_cert:.3f}", f"{n_band/T:.3f}"])

    report("KeyWi 证书认证结果", rows)
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("单层短上下文；query 以 prefill 内 key 近似；"
                       "证书=主方向舍入界+残差省略界；验证证书有效且比 band-norm 更紧。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.31856/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
