# -*- coding: utf-8 -*-
"""共享工具：Qwen3-0.6B 加载、 fake-quant 算子、小张量评测。

所有 demo.py 通过
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_common"))
引入本模块。

设计原则：
- 网络/HF 不可用时自动回退到随机初始化的极小 transformer，保证 demo 逻辑始终可运行；
- 所有量化算子均为"模拟量化"（fake quant：quantize -> dequantize），与论文算法一致；
- 评测只使用小张量/短文本，保证 CPU 可跑。
"""
from __future__ import annotations

import math
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

MODEL_NAME = "Qwen/Qwen3-0.6B"


def load_qwen(device: str = "cpu", dtype: torch.dtype = torch.float32):
    """加载 Qwen3-0.6B；失败时回退随机小模型。返回 (model, tokenizer, source_str)。"""
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer

        tok = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, dtype=dtype)
        model.eval()
        return model, tok, "huggingface:" + MODEL_NAME
    except Exception as e:  # noqa: BLE001
        print(f"[qd_utils] 无法加载 {MODEL_NAME}（{e}），回退到随机 tiny transformer")
        torch.manual_seed(0)
        model = _TinyTransformer(vocab=512, d=64, n_layer=2, n_head=4)
        tok = _TinyTokenizer(vocab=512)
        return model, tok, "random-tiny-transformer(fallback)"


class _TinyTokenizer:
    def __init__(self, vocab: int):
        self.vocab = vocab

    def __call__(self, text: str, return_tensors: str = "pt"):
        ids = [(ord(c) % self.vocab) for c in text][:64]
        ids = ids or [0]
        return {"input_ids": torch.tensor([ids])}

    def decode(self, ids):
        if isinstance(ids, torch.Tensor):
            ids = ids.tolist()
        return "".join(chr(int(i) % 256) for i in ids)


class _TinyTransformer(nn.Module):
    def __init__(self, vocab=512, d=64, n_layer=2, n_head=4):
        super().__init__()
        self.emb = nn.Embedding(vocab, d)
        layer = nn.TransformerEncoderLayer(d, nhead=n_head, dim_feedforward=4 * d,
                                           batch_first=True, norm_first=False)
        self.enc = nn.TransformerEncoder(layer, num_layers=n_layer)
        self.head = nn.Linear(d, vocab)
        self.config = type("C", (), {"vocab_size": vocab})()

    @property
    def device(self):
        return next(self.parameters()).device

    def forward(self, input_ids=None, attention_mask=None, **kw):
        x = self.emb(input_ids)
        mask = None
        if attention_mask is not None:
            n = input_ids.shape[1]
            mask = torch.triu(torch.full((n, n), float("-inf"), device=x.device), diagonal=1)
            if attention_mask.dtype == torch.long:
                mask = mask + (1 - attention_mask)[:, None, :] * float("-inf")
        h = self.enc(x, mask=mask)
        logits = self.head(h)
        return type("O", (), {"logits": logits, "last_hidden_state": h})()


# ---------------------------------------------------------------- 量化算子

def quantize_symmetric_per_channel(w: torch.Tensor, n_bits: int = 8,
                                   axis: int = 0, group_size: int | None = None):
    """对称 per-channel（可选分组）量化 -> 反量化。返回 (w_q, scale)。"""
    w = w.detach().float()
    shape = list(w.shape)
    qmax = 2 ** (n_bits - 1) - 1
    if group_size is not None:
        assert shape[axis] % group_size == 0
        w_g = w.reshape(*shape[:axis], shape[axis] // group_size, group_size, *shape[axis + 1:])
        amax = w_g.abs().amax(dim=axis + 1, keepdim=True).clamp_min(1e-8)
        scale = amax / qmax
        w_q = torch.clamp(torch.round(w_g / scale), -qmax - 1, qmax) * scale
        return w_q.reshape(shape), scale
    amax = w.abs().amax(dim=axis, keepdim=True).clamp_min(1e-8)
    scale = amax / qmax
    w_q = torch.clamp(torch.round(w / scale), -qmax - 1, qmax)
    return w_q * scale, scale


def quantize_asymmetric_per_token(x: torch.Tensor, n_bits: int = 8):
    """非对称 per-token（最后一维）量化 -> 反量化。返回 (x_q, scale, zero)。"""
    x = x.detach().float()
    mn = x.amin(dim=-1, keepdim=True)
    mx = x.amax(dim=-1, keepdim=True)
    scale = ((mx - mn) / (2 ** n_bits - 1)).clamp_min(1e-8)
    zero = torch.round(-mn / scale)
    x_q = torch.clamp(torch.round(x / scale) + zero, 0, 2 ** n_bits - 1)
    return (x_q - zero) * scale, scale, zero


def kl_divergence(p: torch.Tensor, q: torch.Tensor, eps: float = 1e-8):
    """平均 KL(P||Q)，输入 logits。"""
    p = F.log_softmax(p.float().reshape(-1, p.shape[-1]), dim=-1).exp()
    q = F.log_softmax(q.float().reshape(-1, q.shape[-1]), dim=-1).exp()
    return (p * ((p + eps).log() - (q + eps).log())).sum(-1).mean().item()


def next_token_agreement(model, tok, texts, max_len: int = 48):
    """逐句算下一 token top-1 一致率（用于量化前后对比）。"""
    agree, total = 0, 0
    base = model
    for t in texts:
        enc = tok(t, return_tensors="pt")
        ids = enc["input_ids"].to(base.device)[:, :max_len]
        with torch.no_grad():
            logits = base(input_ids=ids).logits
        pred = logits[0, -1].argmax().item()
        agree += 0  # 占位，真正对比在调用侧做
        total += 1
    return pred if total else None


def perplexity_baseline_texts():
    return [
        "人工智能模型压缩的核心技术包括量化、剪枝、知识蒸馏和低秩分解。",
        "量化通过降低权重和激活的数值精度来减少显存占用并加速推理。",
        "二比特量化在保持精度的同时能大幅降低大模型的部署成本。",
        "知识蒸馏将大教师模型的能力迁移到紧凑的学生模型中。",
        "KV 缓存压缩是长上下文推理降低显存的关键技术。",
    ]


def eval_next_token_consistency(model_fp32, model_quant, tok, texts=None):
    """比较量化模型与 FP32 模型在若干短句上的下一 token top-1 一致率。"""
    texts = texts or perplexity_baseline_texts()
    agree = 0
    for t in texts:
        enc = tok(t, return_tensors="pt")
        ids = enc["input_ids"][:, :64]
        with torch.no_grad():
            a = model_fp32(input_ids=ids).logits[0, -1].argmax()
            b = model_quant(input_ids=ids).logits[0, -1].argmax()
        agree += int(a.item() == b.item())
    return agree / len(texts)


def eval_logit_kl(model_fp32, model_quant, tok, texts=None):
    texts = texts or perplexity_baseline_texts()
    kls = []
    for t in texts:
        enc = tok(t, return_tensors="pt")
        ids = enc["input_ids"][:, :64]
        with torch.no_grad():
            a = model_fp32(input_ids=ids).logits
            b = model_quant(input_ids=ids).logits
        kls.append(kl_divergence(a, b))
    return sum(kls) / len(kls)


def get_qwen_linears(model, name_filter=None):
    """收集模型中所有 Linear 层。name_filter 可筛选（如 'mlp'、'q_proj'）。"""
    out = []
    for name, mod in model.named_modules():
        if isinstance(mod, nn.Linear) and (name_filter is None or name_filter in name):
            out.append((name, mod))
    return out


def count_bytes(model):
    n = sum(p.numel() * p.element_size() for p in model.parameters())
    return n


def model_size_mb(model):
    return count_bytes(model) / 1024 / 1024
