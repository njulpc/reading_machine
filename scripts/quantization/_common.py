#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现公共工具：Qwen3-0.6B 加载、小张量回退、误差与 KL 指标。

约定：
- 优先加载真实 Qwen3-0.6B（CPU, fp32）；权重不可用时自动退到合成小张量，
  demo 必须在小张量模式下也能完整走通算法路径（不得空壳）。
- 所有量化均为 CPU 数值模拟（浮点反量化），不代表 packed kernel 的速度或逐位行为。
"""
import math
import os

import torch

torch.set_num_threads(int(os.environ.get("QUANT_THREADS", "4")))

MODEL_ID = os.environ.get("QWEN_MODEL", "Qwen/Qwen3-0.6B")

CALIB_TEXTS = [
    "The history of the printing press begins in the fifteenth century in Europe.",
    "Water boils at one hundred degrees Celsius at standard atmospheric pressure.",
    "Photosynthesis converts sunlight, water and carbon dioxide into oxygen and glucose.",
    "The French Revolution began in seventeen eighty nine and transformed European politics.",
    "A balanced diet should include proteins, carbohydrates, fats, vitamins and minerals.",
    "The speed of light in vacuum is approximately three hundred million meters per second.",
    "Global warming is primarily driven by greenhouse gas emissions from human activities.",
    "The human brain contains roughly eighty six billion neurons connected by synapses.",
]

EVAL_TEXTS = [
    "The committee approved the new budget after a long discussion.",
    "She finished reading the novel in three days during the holiday.",
    "Scientists discovered a new species of frog in the tropical rainforest.",
    "The city council voted to build a new public library downtown.",
]


def get_model_and_tokenizer(model_id=None, dtype=torch.float32):
    """加载 Qwen3-0.6B（CPU）与 tokenizer；失败返回 (None, None)。"""
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer

        mid = model_id or MODEL_ID
        tok = AutoTokenizer.from_pretrained(mid)
        model = AutoModelForCausalLM.from_pretrained(mid, torch_dtype=dtype)
        model.eval().requires_grad_(False)
        return model, tok
    except Exception as e:  # noqa: BLE001
        print(f"[warn] 模型加载失败，退回小张量模式: {type(e).__name__}: {e}")
        return None, None


def toy_linear(in_f=256, out_f=512, seed=0):
    g = torch.Generator().manual_seed(seed)
    w = torch.randn(out_f, in_f, generator=g) * 0.05
    x = torch.randn(32, in_f, generator=g)
    return w, x


def rel_mse(a, b):
    return ((a - b) ** 2).mean().item() / ((a ** 2).mean().item() + 1e-12)


def kl_div_logits(p_logits, q_logits, temperature=1.0):
    """KL(P || Q)，对 batch 维取平均；输入为 logits [B, V]。"""
    p = torch.softmax(p_logits / temperature, dim=-1)
    log_q = torch.log_softmax(q_logits / temperature, dim=-1)
    log_p = torch.log_softmax(p_logits / temperature, dim=-1)
    kl = (p * (log_p - log_q)).sum(-1)
    return kl.mean().item()


def next_token_logits(model, tok, texts):
    """对一组文本取最后一个位置的 next-token logits [B, V]。小张量模式返回 None。"""
    if model is None:
        return None
    enc = tok(texts, return_tensors="pt", padding=True)
    with torch.no_grad():
        out = model(**enc)
    return out.logits[:, -1, :].float()
