#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 TRPQuant（arXiv:2612.38659）核心算法：Token Rearrangement + Channel Pruning + 分支量化。

论文核心（第 4 节）：
  1) ACI：校准集上按能量集中度选出固定活跃通道集 A（占比 rho）；
  2) TR：推理时按 r_i（活跃通道能量占比）以阈值 r_D=0.75 / r_S=0.98 把 token 分为
     Dense / Intermediate / Sparse 三组；
  3) CP：Sparse token 只保留活跃通道贡献（误差上界 sqrt(1-r_S)*||X||*||W_bar||）；
  4) 分支量化：两组在各自通道空间做对称 per-token(激活)/per-channel(权重) 量化
     （论文中 P1/P2 为 FlatQuant 式可学习变换，本复现取 P1=P2=I，
      对应论文消融中的 "FlatQ" 基线情形，隔离验证 TR/CP 路由本身的收益）。

在 Qwen3-0.6B（LLM 部分）上以假量化真实执行 W4A4/W3A3，对比基线"不分组直接量化"。
环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import json
import os
import sys
import time

import torch

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.dirname(_HERE))  # scripts/quantization/_common.py
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, report)

# 论文默认超参
RHO = 0.05        # 活跃通道比例
R_D = 0.75        # Dense/Intermediate 分界
R_S = 0.98        # Intermediate/Sparse 分界


# ---------------- 量化原语（对称，per-token 激活 / per-channel 权重） ----------------
def sym_quant_per_token(x, bits):
    """激活 per-token 对称量化（假量化）。x: [T, D]"""
    qmax = 2 ** (bits - 1) - 1
    scale = x.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / qmax
    return (x / scale).round().clamp(-(qmax + 1), qmax) * scale


def sym_quant_per_channel(w, bits):
    """权重 per-output-channel 对称量化（假量化）。w: [out, in]"""
    qmax = 2 ** (bits - 1) - 1
    scale = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    return (w / scale).round().clamp(-(qmax + 1), qmax) * scale


# ---------------- TRPQuant 线性层前向 ----------------
class TRPLinear:
    """按论文式(5)-(12) 实现的 TR+CP 分支线性层（P1=P2=I 的消融设定）。"""

    def __init__(self, weight, active_idx, wbits, abits):
        self.w = weight                       # [out, in] fp32
        self.active = active_idx              # LongTensor 活跃通道索引
        self.wbits, self.abits = wbits, abits
        self.w_q = sym_quant_per_channel(weight, wbits)
        self.w_q_sub = sym_quant_per_channel(weight[:, active_idx], wbits)

    def __call__(self, x):
        r = (x[:, self.active] ** 2).sum(-1) / (x ** 2).sum(-1).clamp_min(1e-12)
        y = torch.empty(x.shape[0], self.w.shape[0])
        dense_mask = r < R_D
        sparse_mask = r >= R_S
        inter_mask = (~dense_mask) & (~sparse_mask)
        # Dense：标准分支全通道（式 10）
        if dense_mask.any():
            xd = sym_quant_per_token(x[dense_mask], self.abits)
            y[dense_mask] = xd @ self.w_q.T
        # Sparse：剪枝到活跃子空间（式 9/11）
        if sparse_mask.any():
            xs = x[sparse_mask][:, self.active]
            xs = sym_quant_per_token(xs, self.abits)
            y[sparse_mask] = xs @ self.w_q_sub.T
        # Intermediate：双分支分解（式 12，本实现 P=I：残差=非活跃通道、活跃=子空间）
        if inter_mask.any():
            xi = x[inter_mask]
            xa = sym_quant_per_token(xi[:, self.active], self.abits)
            xr = xi.clone()
            xr[:, self.active] = 0.0
            xr = sym_quant_per_token(xr, self.abits)
            y[inter_mask] = xa @ self.w_q_sub.T + xr @ self.w_q.T
        return y


class BaselineLinear:
    """基线：全 token 统一 per-token 激活量化 + per-channel 权重量化（无 TR/CP）。"""

    def __init__(self, weight, wbits, abits):
        self.w_q = sym_quant_per_channel(weight, wbits)
        self.abits = abits

    def __call__(self, x):
        return sym_quant_per_token(x, self.abits) @ self.w_q.T


@torch.no_grad()
def collect_calibration_activations(model, tok, texts, max_len=64):
    """校准前向，收集每层 Linear 输入激活（用于 ACI）。"""
    acts = {}
    hooks = []

    def mk_hook(name):
        def hook(mod, inp, out):
            x = inp[0].reshape(-1, inp[0].shape[-1])
            acts.setdefault(name, []).append(x.detach().clone())
        return hook

    for name, mod in _named_linears(model):
        hooks.append(mod.register_forward_hook(mk_hook(name)))
    for t in texts:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        model(**enc)
    for h in hooks:
        h.remove()
    return {k: torch.cat(v) for k, v in acts.items()}


def _named_linears(model):
    from _common import iter_linear_layers
    return list(iter_linear_layers(model))


@torch.no_grad()
def aci(activations, rho, r_s):
    """论文 Phase-1 活跃通道识别：从稀疏 token 的逐通道最大能量选 top-rho 通道。"""
    r = torch.empty(activations.shape[0])
    # 先算每条 token 的 top-rho 能量集中度，筛出稀疏 token
    k = max(1, int(rho * activations.shape[1]))
    top_val = activations.pow(2).topk(k, dim=-1).values.sum(-1)
    r = top_val / activations.pow(2).sum(-1).clamp_min(1e-12)
    sparse = activations[r >= r_s]
    if sparse.shape[0] < 10:  # 校准集太小时退化为全体 token
        sparse = activations
    g = sparse.pow(2).amax(dim=0)                       # 式(4)
    k_all = max(1, int(rho * activations.shape[1]))
    active = g.topk(k_all).indices.sort().values
    return active, r


@torch.no_grad()
def run_model_with_linears(model, tok, texts, linear_map, max_len=64, collect_stats=False):
    """用自定义线性层替换前向，逐句 teacher-forcing 平均交叉熵。"""
    import torch.nn as nn
    import math
    handles = []
    stats = {"groups": [0, 0, 0], "tokens": 0}
    for name, mod in _named_linears(model):
        if name not in linear_map:
            continue
        custom = linear_map[name]

        def mk(mod_ref, fn):
            def hook(m, inp, out):
                x = inp[0]
                shp = x.shape
                y = fn(x.reshape(-1, shp[-1])).reshape(shp[0], shp[1], -1)
                if collect_stats and hasattr(fn, "w_q_sub"):
                    r = (x.reshape(-1, shp[-1])[:, fn.active] ** 2).sum(-1) / \
                        (x.reshape(-1, shp[-1]) ** 2).sum(-1).clamp_min(1e-12)
                    stats["groups"][0] += int((r < R_D).sum())
                    stats["groups"][1] += int(((r >= R_D) & (r < R_S)).sum())
                    stats["groups"][2] += int((r >= R_S).sum())
                    stats["tokens"] += r.numel()
                return y
            return hook
        handles.append(mod.register_forward_hook(mk(mod, custom)))

    loss_sum, tok_sum = 0.0, 0
    for t in texts:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        out = model(**enc, labels=enc["input_ids"])
        n = enc["input_ids"].numel() - 1
        if n > 0:
            loss_sum += out.loss.item() * n
            tok_sum += n
    for h in handles:
        h.remove()
    return math.exp(loss_sum / max(tok_sum, 1)), stats


@torch.no_grad()
def per_layer_nmse(model, tok, texts, bits):
    """逐层输出 NMSE 对比：基线量化 vs TRPQuant 路由量化。"""
    nmse = {}
    enc_list = [tok(t, return_tensors="pt", truncation=True, max_length=64) for t in texts[:6]]
    for name, mod in _named_linears(model):
        if "mlp" not in name and "q_proj" not in name:
            continue
        inputs, outs = [], []

        def hook_in(m, inp, out):
            inputs.append(inp[0].reshape(-1, inp[0].shape[-1]).detach().clone())

        def hook_out(m, inp, out):
            outs.append(out.detach().clone().reshape(-1, out.shape[-1]))

        h2 = mod.register_forward_hook(hook_in)
        h3 = mod.register_forward_hook(hook_out)
        for enc in enc_list:
            model(**enc)
        h2.remove(); h3.remove()
        x = torch.cat(inputs)
        y0 = torch.cat(outs)
        base = BaselineLinear(mod.weight.data, bits, bits)
        y_base = base(x)
        base_err = (y_base - y0).pow(2).sum().item()
        active, _ = aci(x, RHO, R_S)
        trp = TRPLinear(mod.weight.data, active, bits, bits)
        y_trp = trp(x)
        trp_err = (y_trp - y0).pow(2).sum().item()
        n = y0.pow(2).sum().item()
        nmse[name] = (base_err / max(n, 1e-9), trp_err / max(n, 1e-9))
    return nmse


def main():
    t0 = time.time()
    torch.manual_seed(42)
    model, tok = get_model_and_tokenizer()
    print(f"[setup] Qwen3-0.6B 加载完成 {time.time()-t0:.1f}s", flush=True)

    ppl_fp16 = eval_perplexity(model, tok)
    print(f"[eval] FP16(实际 fp32 计算) 困惑度: {ppl_fp16:.4f}", flush=True)

    calib_acts = collect_calibration_activations(model, tok, CALIB_TEXTS)
    actives = {}
    for name, x in calib_acts.items():
        actives[name], _ = aci(x, RHO, R_S)
    print(f"[ACI] 完成 {len(actives)} 层活跃通道识别 (rho={RHO}, r_S={R_S})", flush=True)

    results = {"fp32_ppl": ppl_fp16, "settings": {}}
    for bits, abits in ((4, 4), (4, 8), (3, 3)):
        # 基线：全层统一量化
        base_map = {name: BaselineLinear(mod.weight.data, bits, abits)
                    for name, mod in _named_linears(model)
                    if name != 'lm_head'}
        ppl_base, _ = run_model_with_linears(model, tok, EVAL_TEXTS, base_map)
        # TRPQuant 路由
        trp_map = {name: TRPLinear(mod.weight.data, actives[name], bits, abits)
                   for name, mod in _named_linears(model)
                   if name != 'lm_head'}
        ppl_trp, stats = run_model_with_linears(model, tok, EVAL_TEXTS, trp_map,
                                                collect_stats=True)
        g = stats["groups"]
        tot = max(stats["tokens"], 1)
        results["settings"][f"W{bits}A{abits}"] = {
            "baseline_ppl": round(ppl_base, 4),
            "trpquant_ppl": round(ppl_trp, 4),
            "relative_ppl_drop_pct": round((ppl_base - ppl_trp) / ppl_base * 100, 2),
            "token_group_share": {"dense": round(g[0]/tot*100, 1),
                                  "intermediate": round(g[1]/tot*100, 1),
                                  "sparse": round(g[2]/tot*100, 1)},
        }
        print(f"[W{bits}A{abits}] baseline={ppl_base:.4f}  TRPQuant={ppl_trp:.4f}  "
              f"相对下降 {(ppl_base-ppl_trp)/ppl_base*100:.2f}%  "
              f"分组占比 dense/inter/sparse = {g[0]/tot*100:.1f}/{g[1]/tot*100:.1f}/{g[2]/tot*100:.1f}%",
              flush=True)

    nmse = per_layer_nmse(model, tok, CALIB_TEXTS[:8], 4)
    rows = [["layer", "baseline_nmse", "trpquant_nmse"]]
    for k, (b, t) in nmse.items():
        rows.append([k, f"{b:.6f}", f"{t:.6f}"])
    report("W4A4 逐层输出 NMSE（基线 vs TRPQuant 路由）", rows)
    results["nmse_w4a4"] = {k: [round(b, 8), round(t, 8)] for k, (b, t) in nmse.items()}

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    json.dump(results, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"\n[done] {time.time()-t0:.1f}s -> {out}")


if __name__ == "__main__":
    main()
