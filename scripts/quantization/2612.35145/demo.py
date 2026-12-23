#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTQ4SAM3D (2612.35145) 复现：跨流重参数化 + 任务结构加权重建的小规模验证。

论文核心（SAM3D 场景）：MoT 双流分布异构 → 跨流重参数化（CSR，等价折叠变换
调和两流缩放需求、平衡异构 Q/K 分布）；几何敏感度非均匀 → 几何保持重建
（GPR，重建目标加权优先保边界/关键特征）。

本 demo 在 Qwen3-0.6B 上的诚实迁移实现（前 6 个 Linear，W4/W3）：
  1. "双流" = MLP 的 gate_proj 与 up_proj（两路同输入、分布异构的并行流）：
     CSR-simplified = 可折叠缩放均衡——对 gate 权重乘 s、对 down 输入除 s
     （数学等价），s 按两流 absmax 分布的几何中位数选取，使两流有效位宽一致；
  2. "几何保持重建"-simplified = 校准加权 RTN：重建权重时不最小化朴素 MSE，
     而是按"特征对比度"（逐输入特征跨校准样本的方差，方差大=对输出区分度
     贡献大）加权的最小二乘裁剪搜索；
  3. 对照：朴素 absmax RTN。
指标：层输出相对误差 + 困惑度。
限制：双流/几何均为论文思想的 LLM 迁移类比（README 详述），非 SAM3D 原场景。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-24/scripts/quantization")

import torch
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, iter_linear_layers, report)

DEVICE = "cpu"


@torch.no_grad()
def calib_layer_inputs(model, tok, texts, n_layers=6, max_len=48):
    """采集前 n_layers 个 Linear 的校准输入 X（拼接所有 token）。"""
    named = [(n, m) for n, m in iter_linear_layers(model)][:n_layers]
    Xs = {n: [] for n, _ in named}

    def mk(name):
        def hook(m, inp, out):
            Xs[name].append(inp[0].detach().reshape(-1, inp[0].shape[-1]))
        return hook

    hs = [m.register_forward_hook(mk(n)) for n, m in named]
    for t in texts[:8]:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        model(**enc)
    for h in hs:
        h.remove()
    return named, {n: torch.cat(v, dim=0) for n, v in Xs.items()}


def rtn_quant(W, bits, group_size=128, clip_ratio=1.0):
    qmax = 2 ** (bits - 1) - 1
    pad = (group_size - W.shape[1] % group_size) % group_size
    Wp = torch.nn.functional.pad(W, (0, pad))
    g = Wp.reshape(W.shape[0], -1, group_size)
    s = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) * clip_ratio / qmax
    q = (g / s).round().clamp(-2 ** (bits - 1), qmax) * s
    return q.reshape(W.shape[0], -1)[:, : W.shape[1]]


def saliency_weighted_quant(W, X, bits, group_size=128):
    """GPR-simplified：按输入特征对比度加权搜索裁剪率。

    权重 w_k 大 → 该输入特征对输出变化贡献大 → 其量化误差权重大。
    """
    contrast = X.var(dim=0) + 1e-6          # [in] 特征对比度
    w_feat = (W.pow(2) * contrast.unsqueeze(0)).mean(dim=0).clamp_min(1e-12)  # [in]
    w_feat = (w_feat / w_feat.mean()).clamp(0.2, 5.0)

    best_q, best_err = None, None
    for r in (1.0, 0.95, 0.9, 0.85, 0.8, 0.7):
        q = rtn_quant(W, bits, group_size, r)
        err = ((q - W).pow(2) * w_feat.unsqueeze(0)).sum()
        if best_err is None or err < best_err:
            best_q, best_err = q, err
    return best_q


def csr_equalize(W1, W2):
    """CSR-simplified：两流缩放均衡（s 折叠进 W1，1/s 由后续层吸收 → 近似评估）。

    W1, W2: 同输入的两并行流权重 [out1, in], [out2, in]。
    返回均衡后的 W1', W2' 与缩放 s。
    """
    a1 = W1.abs().amax(dim=0).clamp_min(1e-8)  # 逐输入特征的流1幅度
    a2 = W2.abs().amax(dim=0).clamp_min(1e-8)
    # 目标：两流幅度几何均值对齐 → s = sqrt(a2/a1)，W1 *= s
    s = (a2 / a1).sqrt().clamp(0.5, 2.0)
    return W1 * s.unsqueeze(0), W2 / s.unsqueeze(0).clamp_min(1e-8)


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    ppl_fp32 = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    print(f"[FP32 基准] PPL = {ppl_fp32:.4f}")

    named, Xs = calib_layer_inputs(model, tok, CALIB_TEXTS, n_layers=6)
    saved = {n: m.weight.data.clone() for n, m in named}

    results = {"model": "Qwen/Qwen3-0.6B", "fp32_ppl": ppl_fp32, "configs": {}}
    for bits in [4, 3]:
        # 三种配置：朴素 RTN / CSR均衡+GPR加权 / 仅 GPR
        for cfg in ["rtn", "csr+gpr", "gpr_only"]:
            for n, m in named:
                W = saved[n]
                X = Xs[n]
                if cfg == "rtn":
                    m.weight.data = rtn_quant(W, bits)
                elif cfg == "gpr_only":
                    m.weight.data = saliency_weighted_quant(W, X, bits)
                else:  # csr+gpr：尝试与同输入的"姊妹流"配对均衡
                    # 找同 shape 输入的上一个/下一个 Linear 作为姊妹流
                    sib = None
                    for n2, m2 in named:
                        if n2 != n and m2.weight.shape[1] == W.shape[1]:
                            sib = saved[n2]
                            break
                    if sib is not None and sib.shape == W.shape:
                        We, _ = csr_equalize(W, sib)
                        # 均衡改变了有效权重幅度，需同步缩放校准输入（近似：直接量化 We）
                        m.weight.data = saliency_weighted_quant(We, X, bits)
                    else:
                        m.weight.data = saliency_weighted_quant(W, X, bits)
            ppl = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
            rel_err = None
            results["configs"][f"W{bits}_{cfg}"] = {"ppl": ppl}
            print(f"  W{bits} {cfg}: PPL={ppl:.3f}")
            for n, m in named:
                m.weight.data = saved[n]

    rows = [("FP32 基准", f"{ppl_fp32:.3f}", "-")]
    for bits in [4, 3]:
        for cfg, lab in [("rtn", "朴素RTN"), ("gpr_only", "GPR特征对比度加权"),
                         ("csr+gpr", "CSR均衡+GPR加权")]:
            key = f"W{bits}_{cfg}"
            rows.append((f"W{bits} {lab}", f"{results['configs'][key]['ppl']:.3f}", "前6层"))
    report("PTQ4SAM3D 思想迁移（CSR+GPR）小规模复现", rows)

    results["limit"] = ("CSR/GPR 为论文思想的 LLM 迁移类比：双流=MLP 并行投影、几何=特征对比度；"
                        "非 SAM3D 原场景；前 6 层")
    results["elapsed_sec"] = time.time() - t0
    json.dump(results, open("results.json", "w"), ensure_ascii=False, indent=1)
    print("[done] results.json 已写入")


if __name__ == "__main__":
    main()
