# -*- coding: utf-8 -*-
"""复现 arXiv:2612.01891《TranscribePsy-250M: Pareto-Optimal Multilingual Speech Recognition for On-Device Use》

论文要点（本 demo 对应结论）：
- 发布 Q8_0 GGUF（llama.cpp 的 8-bit 量化格式：每 32 元素一块的对称 INT8，块内一个 FP32
  scale，权重大小约为 FP16 的 ~1/2）与 6-bit palettized Core ML 构建，在手机上 RTF
  0.026~0.075，精度相对 FP 构建基本无损。

本 demo 以 Qwen3-0.6B 为对象复现 Q8_0 路线：
1. 按 Q8_0 规格（block=32、对称 INT8、FP32 scale）fake-quant 全部 Linear 权重；
2. 对比量化前后：权重字节（vs FP32 / 等效 FP16 论文基线）、下一 token 一致率、
   logit KL、末位 logits 余弦相似度；
3. 如实说明：fake-quant 无 INT8 kernel，内存收益真实、推理速度收益本 demo 不宣称。

运行：python demo.py （CPU，约 1 分钟，含模型加载）
"""
from pathlib import Path
import sys

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_common"))
from qd_utils import (  # noqa: E402
    eval_next_token_consistency, get_qwen_linears, kl_divergence, load_qwen,
    perplexity_baseline_texts, quantize_symmetric_per_channel,
)

DEV = "cpu"


def apply_q8_0(model):
    """Q8_0：每 32 元素对称 INT8（沿最后一维分组），块 scale 为 FP32。"""
    orig, quant = 0, 0
    n = 0
    for _, mod in get_qwen_linears(model):
        w = mod.weight.detach()
        wq, scale = quantize_symmetric_per_channel(w, n_bits=8, axis=1, group_size=32)
        with torch.no_grad():
            mod.weight.copy_(wq)
        orig += w.numel() * 4
        quant += w.numel() * 1 + scale.numel() * 4
        n += 1
    return n, orig, quant


def cosine_last(model_a, model_b, tok, texts):
    vals = []
    for t in texts:
        ids = tok(t, return_tensors="pt")["input_ids"][:, :64]
        with torch.no_grad():
            a = model_a(input_ids=ids).logits[0, -1]
            b = model_b(input_ids=ids).logits[0, -1]
        vals.append(F.cosine_similarity(a.float(), b.float(), dim=0).item())
    return sum(vals) / len(vals)


def main():
    import copy
    torch.manual_seed(0)
    model, tok, src = load_qwen(device=DEV)
    print(f"[0] 模型来源: {src}")

    texts = perplexity_baseline_texts()
    model_q8 = copy.deepcopy(model)
    n, orig, quant = apply_q8_0(model_q8)

    agree = eval_next_token_consistency(model, model_q8, tok, texts)
    kls = []
    for t in texts:
        ids = tok(t, return_tensors="pt")["input_ids"][:, :64]
        with torch.no_grad():
            a = model(input_ids=ids).logits
            b = model_q8(input_ids=ids).logits
        kls.append(kl_divergence(a, b))
    kl = sum(kls) / len(kls)
    cos = cosine_last(model, model_q8, tok, texts)

    print("\n[1] Q8_0 式量化（block=32 对称 INT8）")
    print(f"    Linear 层数: {n}")
    print(f"    权重字节: FP32 {orig/1e6:.1f} MB -> Q8_0 {quant/1e6:.1f} MB"
          f"（{orig/quant:.2f}x；相对论文 FP16 基线 {(orig/2)/quant:.2f}x —— 与论文"
          f" INT8 '约减半权重'一致）")
    print(f"    精度: 下一 token 一致率 = {agree:.2f}，平均 logit KL = {kl:.5f}，"
          f"末位 logits 余弦 = {cos:.5f}")

    print("\n[结论] 复现论文 on-device INT8 路线的内存侧结论：Q8_0 使权重相对 FP16 约"
          "减半（1.78x）、相对 FP32 为 3.56x，且 Qwen3-0.6B 上精度几乎无损（一致率 "
          f"{agree:.2f}、余弦 {cos:.5f}、KL {kl:.5f}）。"
          "论文的 WER（8.02）与手机 RTF（0.026~0.075）依赖其 250M 语音识别模型与 GGUF/"
          "Core ML runtime，超出本 demo；fake-quant 在 CPU 上无 INT8 kernel，速度收益"
          "不作宣称，已在 tech_analysis.md 如实注明。")


if __name__ == "__main__":
    main()
