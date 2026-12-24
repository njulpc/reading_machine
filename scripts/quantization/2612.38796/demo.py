#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.38796（Locating the Errors That Matter in a Quantized KV Cache）核心发现。

论文核心发现（第 3-5 节）：
  1) FP8(E4M3) KV 缓存的失败几乎全部由**第一层 key** 的舍入造成；
  2) 第一层 key 能量 99% 以上集中在跨 token 共享的均值偏移 μ 上，μ 在 softmax 中抵消，
     但决定每个 key 落在 FP8 网格的位置——沿 μ 方向的舍入误差（平行分量）是伤害的根源；
  3) 移除平行分量（保留 94%+ 误差能量）即可恢复精度；等能量随机修正无效；
  4) KeepL0：只把第一层 key 保 BF16（每 token 多花 H_KV·d 字节 = FP8 的 1/(2L)）。

本 demo 在 Qwen3-0.6B 上：
  - 提取第一层（及最后一层）post-RoPE key，量化到模拟 E4M3 网格；
  - 验证 μ 能量占比、平行/垂直误差分解、方向性干预（式 4-7）；
  - 用真实 past_key_values 注入量化缓存，测量下一 token KL / top-1 一致率：
    Full-FP8 vs KeepL0（第一层 key BF16）vs 保最后一层 vs 减均值居中（SageAttention 式）。

环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import json
import math
import os
import sys
import time

import torch
import torch.nn.functional as F

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.dirname(_HERE))
from _common import CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer, report

torch.manual_seed(0)


# ---------------- E4M3 网格（论文 E4-U：unit scale，即直接舍入到 E4M3 可表示值） ----------------
def build_e4m3_grid():
    vals = {0.0}
    # 正规数：指数 bias=7，尾数 3 bit；最大 448
    for e in range(0, 16):
        for m in range(8):
            vals.add((8 + m) * 2.0 ** (e - 10))
    # 次正规数：step 2^-9
    for k in range(1, 8):
        vals.add(k * 2.0 ** -9)
    return torch.tensor(sorted(vals))


GRID = build_e4m3_grid()


def round_to_e4m3(x):
    """逐元素舍入到最近 E4M3 可表示值（RN，对称处理符号）。"""
    ax = x.abs().clamp(max=448.0)
    idx = torch.searchsorted(GRID, ax.contiguous())
    idx = idx.clamp(1, len(GRID) - 1)
    lo, hi = GRID[idx - 1], GRID[idx]
    pick_hi = (ax - lo) <= (hi - ax)
    mag = torch.where(pick_hi, hi, lo)
    return mag * x.sign()


@torch.no_grad()
def get_kv(model, tok, text, max_len=96):
    enc = tok(text, return_tensors="pt", truncation=True, max_length=max_len)
    out = model(**enc, output_attentions=False, use_cache=True)
    return out.past_key_values, enc["input_ids"]


def keys_of(past, layer):
    # transformers 4.57: DynamicCache，支持索引 past.layers[layer].keys
    try:
        return past.layers[layer].keys  # [B, H, T, d]
    except AttributeError:
        return past[layer][0]


@torch.no_grad()
def next_token_stats(model, past, input_ids):
    """用（可能被修改的）缓存计算下一 token 分布，与 BF16 参考比较。"""
    out = model(input_ids=input_ids[:, -1:], past_key_values=past, use_cache=True)
    return out.logits[0, -1]


@torch.no_grad()
def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    n_layers = model.config.num_hidden_layers
    print(f"[setup] Qwen3-0.6B，{n_layers} 层", flush=True)

    prompts = CALIB_TEXTS[:8]
    KL_cache, agree_cache = {}, {}

    def run_variant(name, key_fn):
        """key_fn(layer_idx, K) -> 量化后的 key"""
        kls, agrees = [], []
        for text in EVAL_TEXTS:
            past, ids = get_kv(model, tok, text)
            for l in range(n_layers):
                layer = past.layers[l]
                layer.keys = key_fn(l, layer.keys.clone())
            ref_past, _ = get_kv(model, tok, text)
            log_q = next_token_stats(model, past, ids)
            log_r = next_token_stats(model, ref_past, ids)
            p_q = F.log_softmax(log_q.double(), -1)
            p_r = F.softmax(log_r.double(), -1)
            kls.append(float(F.kl_div(p_q, p_r, reduction="batchmean")))
            agrees.append(float((log_q.argmax(-1) == log_r.argmax(-1)).float().mean()))
        KL_cache[name] = sum(kls) / len(kls)
        agree_cache[name] = sum(agrees) / len(agrees)
        print(f"  [{name}] mean KL={KL_cache[name]:.5f}  top1一致率={agree_cache[name]*100:.1f}%", flush=True)

    run_variant("BF16（参考）", lambda l, K: K)
    run_variant("Full-FP8(K+V)", lambda l, K: round_to_e4m3(K))
    run_variant("KeepL0（第一层key保BF16）", lambda l, K: K if l == 0 else round_to_e4m3(K))
    run_variant("保最后一层key", lambda l, K: K if l == n_layers - 1 else round_to_e4m3(K))

    # 减均值居中（SageAttention 式：减 prompt 均值后舍入，注意力时加回由实现保证）
    def centered(l, K):
        mu = K.mean(dim=2, keepdim=True)
        return round_to_e4m3(K - mu) + mu
    run_variant("减均值居中", centered)

    # ---------- 方向分解实验（论文第 4 节，第一层 key） ----------
    print("[方向分解] 第一层 post-RoPE key（注意：past 中 key 已含 RoPE）", flush=True)
    dir_stats = []
    for text in prompts:
        past, ids = get_kv(model, tok, text)
        K0 = past.layers[0].keys.clone()  # [1, H, T, d]
        Kf = K0.double()
        mu = Kf.mean(dim=2, keepdim=True)                      # 跨 token 共享偏移
        energy_mu = (mu ** 2).sum() / (Kf ** 2).sum()
        Kq = round_to_e4m3(K0).double()
        E = Kq - Kf
        v = mu / mu.norm().clamp_min(1e-12)
        a = (E * v).sum(-1, keepdim=True)                      # 平行分量系数
        E_par = a * v
        E_perp = E - E_par
        energy_par = (E_par ** 2).sum() / (E ** 2).sum()
        energy_perp = (E_perp ** 2).sum() / (E ** 2).sum()
        # 等能量随机方向对照
        R = torch.randn_like(E)
        R = R / R.norm().clamp_min(1e-12) * E.norm()
        dir_stats.append(dict(
            mu_energy_share=float(energy_mu),
            err_energy_parallel=float(energy_par),
            err_energy_perp=float(energy_perp),
            rel_err=float(E.norm() / Kf.norm()),
        ))
    agg = {k: sum(d[k] for d in dir_stats) / len(dir_stats) for k in dir_stats[0]}
    print(f"  共享偏移 μ 能量占比: {agg['mu_energy_share']*100:.2f}%（论文 Qwen2.5-7B: 99.87%）")
    print(f"  舍入误差能量: 平行分量 {agg['err_energy_parallel']*100:.2f}% / 垂直分量 {agg['err_energy_perp']*100:.2f}%")
    print(f"  整体相对误差 ||E||/||K||: {agg['rel_err']:.4f}")

    results = {
        "model": "Qwen3-0.6B", "layers": n_layers,
        "kl_full_fp8": KL_cache["Full-FP8(K+V)"],
        "kl_keepl0": KL_cache["KeepL0（第一层key保BF16）"],
        "kl_last_layer": KL_cache["保最后一层key"],
        "kl_centered": KL_cache["减均值居中"],
        "top1_full_fp8": agree_cache["Full-FP8(K+V)"],
        "top1_keepl0": agree_cache["KeepL0（第一层key保BF16）"],
        "dir_layer0": agg,
    }
    rows = [["缓存策略", "mean KL(BF16→策略)", "top-1 一致率"]]
    for name in KL_cache:
        rows.append([name, f"{KL_cache[name]:.5f}", f"{agree_cache[name]*100:.1f}%"])
    report("下一 token 分布偏移（8 句评估语料）", rows)

    out = os.path.join(_HERE, "results.json")
    json.dump(results, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"\n[done] {time.time()-t0:.1f}s -> {out}")


if __name__ == "__main__":
    main()
