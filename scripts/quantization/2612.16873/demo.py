#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.16873《DASH/BiDASH》的核心思想：保住开放词汇语义的二值检测头。

复现内容（Qwen3-0.6B 假量化 CPU 复现，lm_head 充当 open-vocab 分类头）：
1. FP 头基线：真实 next-token 在词表上的排序（GT rank、Top-5 recall）。
2. 1-bit 头（BiDASH 式）：权重按符号二值化 + 每输出通道 scale
   （XNOR 语义的假量化），观察 GT rank 退化（论文：rank 3→12）。
3. 1-bit + 稠密对齐校准（DSA 代理）：按校准集为每输出通道学习
   scale、对输入做中心化处理，把 location-wise 排序对齐 FP 头。
4. 指标：GT rank 中位数、Top-5 recall、与 FP 预测一致率@1。

环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch

from _common import CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer, report


def binarize(w, scale=None):
    """1-bit 权重：sign(w) × per-output-channel scale。"""
    if scale is None:
        scale = w.abs().mean(dim=1, keepdim=True).clamp_min(1e-8)
    return w.sign() * scale, scale


@torch.no_grad()
def head_stats(model, tok, mode):
    """对 lm_head 施加 mode ∈ {fp, bin, bin+align}，评估排序语义保持。"""
    head = model.lm_head if hasattr(model, "lm_head") else model.get_output_embeddings()
    W = head.weight.data.float()
    W0 = W.clone()

    if mode == "bin":
        Wb, _ = binarize(W)
        head.weight.data.copy_(Wb.to(head.weight.dtype))
    elif mode == "bin+align":
        # 校准：最小二乘拟合每通道 scale 使二值头的 logits 逼近 FP logits
        enc = tok(CALIB_TEXTS[:6], return_tensors="pt", padding=True, truncation=True, max_length=32)
        h = model.model(**enc).last_hidden_state  # [B,T,D]
        X = h.reshape(-1, h.shape[-1]).float()      # token 特征
        Wb = W.sign()
        num = (X @ (Wb * W0).T).sum(0)
        den = (X @ Wb.T).pow(2).sum(0).clamp_min(1e-6)
        s = (num / den).clamp_min(0.0)
        head.weight.data.copy_((Wb * s.unsqueeze(1)).to(head.weight.dtype))

    ranks, top5_hit, agree = [], 0, 0
    n_tok = 0
    head.weight.data.copy_(W0)          # 先恢复 FP 头
    logits_fp_all = []
    encs = [tok(t, return_tensors="pt", truncation=True, max_length=64) for t in EVAL_TEXTS]
    for enc in encs:
        logits_fp_all.append(model(**enc).logits[0, :-1])
    if mode != "fp":                     # 施加量化头
        head.weight.data.copy_(Wb.to(head.weight.dtype) if mode == "bin"
                               else (Wb * s.unsqueeze(1)).to(head.weight.dtype))
    for enc, logits_fp in zip(encs, logits_fp_all):
        labels = enc["input_ids"][0, 1:]
        logits_q = model(**enc).logits[0, :-1] if mode != "fp" else logits_fp
        for i in range(labels.shape[0]):
            gt = labels[i].item()
            r_fp = (logits_fp[i] > logits_fp[i, gt]).sum().item()
            r_q = (logits_q[i] > logits_q[i, gt]).sum().item()
            ranks.append((r_fp, r_q))
            top5_hit += int(r_q <= 5)
            agree += int(logits_q[i].argmax() == logits_fp[i].argmax())
            n_tok += 1

    head.weight.data.copy_(W0)
    med_fp = sorted(r[0] for r in ranks)[len(ranks) // 2]
    med_q = sorted(r[1] for r in ranks)[len(ranks) // 2]
    return {"GT rank 中位数(FP)": med_fp, "GT rank 中位数(量化)": med_q,
            "Top-5 recall": f"{top5_hit/n_tok*100:.1f}%", "一致率@1": f"{agree/n_tok*100:.1f}%"}


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()

    rows = [["头配置", "GT rank(FP)", "GT rank(量化)", "Top-5 recall", "一致率@1"]]
    for mode, tag in [("fp", "FP 头(DASH)"), ("bin", "1-bit 头(BiDASH)"), ("bin+align", "1-bit + 稠密对齐校准")]:
        st = head_stats(model, tok, mode)
        rows.append([tag, st["GT rank 中位数(FP)"], st["GT rank 中位数(量化)"],
                     st["Top-5 recall"], st["一致率@1"]])
        print(f"[head] {tag}: rank {st['GT rank 中位数(FP)']}→{st['GT rank 中位数(量化)']} "
              f"top5 {st['Top-5 recall']} agree {st['一致率@1']} ({time.time()-t0:.0f}s)", flush=True)

    report("二值头开放词汇排序语义保持", rows)
    print(f"[done] 总耗时 {time.time()-t0:.0f}s；预期：1-bit 使 rank 退化，校准后部分恢复（DSA 效应方向）")


if __name__ == "__main__":
    main()
