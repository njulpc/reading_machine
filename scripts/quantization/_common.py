#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scripts/quantization 共享工具：Qwen3-0.6B 加载、校准集、RTN 量化、困惑度评估。

所有 demo.py 通过 `from _common import ...` 复用本模块。
环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
说明：CPU 上采用"假量化"（权重/激活数值被真实约束到量化网格上再参与计算），
这与 GPU 上 packed-int kernel 的数值结果等价；存储节省按解析方式单独报告。
"""
import math
import os
import time

import torch
import torch.nn as nn

# 默认 Qwen3-0.6B（HF hub 已缓存），可用环境变量 QWEN_MODEL 覆盖
MODEL_ID = os.environ.get("QWEN_MODEL", "Qwen/Qwen3-0.6B")

# ---------------- 校准与评估语料（内置小样本，避免外网数据依赖） ----------------
CALIB_TEXTS = [
    "The history of the printing press begins in the fifteenth century in Europe.",
    "Water boils at one hundred degrees Celsius at standard atmospheric pressure.",
    "Photosynthesis converts sunlight, water and carbon dioxide into oxygen and glucose.",
    "The French Revolution began in seventeen eighty nine and transformed European politics.",
    "A balanced diet should include proteins, carbohydrates, fats, vitamins and minerals.",
    "The speed of light in vacuum is approximately three hundred million meters per second.",
    "Global warming is primarily driven by greenhouse gas emissions from human activities.",
    "The human brain contains roughly eighty six billion neurons connected by synapses.",
    "Electric vehicles use rechargeable battery packs instead of internal combustion engines.",
    "The Amazon rainforest produces a significant fraction of the world's oxygen supply.",
    "Mathematics is the study of numbers, quantities, shapes and patterns and their relationships.",
    "The industrial revolution started in Britain and spread across Europe and North America.",
    "Regular exercise improves cardiovascular health and reduces the risk of chronic disease.",
    "The internet connects billions of devices through standardized communication protocols.",
    "Honey bees communicate the location of food sources through a waggle dance.",
    "The theory of evolution by natural selection was proposed by Charles Darwin.",
    "Mount Everest is the highest mountain above sea level on planet Earth.",
    "Renewable energy sources include solar, wind, hydroelectric and geothermal power.",
]

EVAL_TEXTS = [
    "The committee approved the new budget after a long discussion.",
    "She finished reading the novel in three days during the holiday.",
    "Scientists discovered a new species of frog in the tropical rainforest.",
    "The city council voted to build a new public library downtown.",
    "He learned to play the piano when he was seven years old.",
    "The storm caused severe damage to crops along the coastal region.",
    "Engineers designed a bridge that can withstand strong earthquakes.",
    "The museum exhibition attracted thousands of visitors last weekend.",
]


def get_model_and_tokenizer(model_id=None, dtype=torch.float32):
    """加载 Qwen3-0.6B（CPU, float32）与 tokenizer。"""
    from transformers import AutoModelForCausalLM, AutoTokenizer

    mid = model_id or MODEL_ID
    tok = AutoTokenizer.from_pretrained(mid)
    model = AutoModelForCausalLM.from_pretrained(mid, torch_dtype=dtype)
    model.eval().requires_grad_(False)
    return model, tok


def iter_linear_layers(model, name_filter=None):
    """yield (name, nn.Linear)，可过滤（如仅 MLP 投影）。"""
    for name, mod in model.named_modules():
        if isinstance(mod, nn.Linear):
            if name_filter is None or name_filter in name:
                yield name, mod


# ---------------- 量化原语 ----------------

def quantize_tensor_rtn(w, bits, group_size=-1, symmetric=True, clip="absmax"):
    """RTN 量化（假量化实现）。w: [out, in]。返回 (w_q, info)。

    clip: "absmax" | "mse" —— "mse" 用校准搜索最优裁剪率（GPTQ-lite 风格的校准裁剪）。
    """
    assert bits in (2, 3, 4, 8)
    qmax = 2 ** (bits - 1) - 1
    qmin = -(2 ** (bits - 1))
    orig_shape = w.shape
    if group_size > 0:
        pad = (group_size - w.shape[1] % group_size) % group_size
        wp = torch.nn.functional.pad(w, (0, pad))
        groups = wp.reshape(wp.shape[0], -1, group_size)
    else:
        groups = w.reshape(w.shape[0], 1, -1)

    def grid_quant(g):
        if clip == "absmax":
            scale = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / qmax
        elif clip == "mse":
            absmax = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / qmax
            best_scale = absmax.clone()
            best_err = torch.full_like(absmax, float("inf"))
            for r in (1.0, 0.95, 0.9, 0.85, 0.8, 0.7):
                s = absmax * r
                q = (g / s).round().clamp(qmin, qmax) * s
                err = (q - g).pow(2).mean(dim=-1, keepdim=True)
                better = err < best_err
                best_scale = torch.where(better, s, best_scale)
                best_err = torch.where(better, err, best_err)
            scale = best_scale
        else:
            raise ValueError(clip)
        zero = torch.zeros_like(scale)
        if not symmetric:
            zero = g.mean(dim=-1, keepdim=True)
        q = ((g - zero) / scale).round().clamp(qmin, qmax) * scale + zero
        return q, scale

    q_groups, _ = grid_quant(groups)
    w_q = q_groups.reshape(groups.shape[0], -1)[:, : orig_shape[1]].reshape(orig_shape)
    return w_q, {"bits": bits, "group_size": group_size, "clip": clip}


def fake_quant_apply(model, bits, group_size=128, symmetric=True, clip="absmax",
                     name_filter=None, progress_every=8):
    """对模型线性层做 RTN 假量化，返回统计信息。"""
    n_layers = 0
    t0 = time.time()
    for i, (name, mod) in enumerate(iter_linear_layers(model, name_filter)):
        w_q, _ = quantize_tensor_rtn(mod.weight.data, bits, group_size, symmetric, clip)
        mod.weight.data.copy_(w_q)
        n_layers += 1
        if i % progress_every == 0:
            print(f"  [quantize] {i+1} 层已处理 ({time.time()-t0:.1f}s)", flush=True)
    return {"n_layers": n_layers, "seconds": time.time() - t0}


def fp4_grid_quantize_tensor(x, mantissa_bits=1):
    """模拟 FP4(E2M1) 激活量化：把数值舍入到 E2M1 可表示网格（假量化）。"""
    # E2M1 可表示的正值集合（指数 2 bit 偏置 1，尾数 1 bit）
    vals = set()
    for e in range(0, 4):
        for m in (0.0, 0.5):
            vals.add((1 + m) * (2 ** (e - 1)))
    vals |= {0.0, 0.5, 0.25, 0.75}  # subnormals: 0, 0.5*2^-0?  E2M1 subnormal step 0.25
    grid = torch.tensor(sorted(vals))
    ax = x.abs()
    idx = torch.searchsorted(grid, ax)
    idx = idx.clamp(1, len(grid) - 1)
    lower, upper = grid[idx - 1], grid[idx]
    pick_upper = (ax - lower) < (upper - ax)
    mag = torch.where(pick_upper, upper, lower)
    return mag * x.sign()


# ---------------- 评估 ----------------

@torch.no_grad()
def eval_perplexity(model, tok, texts=None, max_len=64):
    """逐句 teacher-forcing 困惑度（按 token 数加权的平均交叉熵取 exp）。"""
    texts = texts or EVAL_TEXTS
    model.eval()
    loss_sum, tok_sum = 0.0, 0
    for t in texts:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        out = model(**enc, labels=enc["input_ids"])
        n = enc["input_ids"].numel() - 1
        if n > 0:
            loss_sum += out.loss.item() * n
            tok_sum += n
    return math.exp(loss_sum / max(tok_sum, 1))


def report(title, rows):
    """打印对齐表格。rows: list of list。"""
    widths = [max(len(str(r[i])) for r in rows) for i in range(len(rows[0]))]
    print("\n" + title)
    for r in rows:
        print("  " + " | ".join(str(c).ljust(widths[i]) for i, c in enumerate(r)))


def est_weight_mib(n_params, bits):
    return n_params * bits / 8 / (1024 ** 2)
