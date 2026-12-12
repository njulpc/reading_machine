#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.16186《ASIQ: Adaptive-Scale Integer Quantization》的核心算法。

复现内容（Qwen3-0.6B 假量化 CPU 复现）：
1. 阵列级均匀 INT 量化（基线）：B-bit 单 scale，量化网格均匀。
2. ASIQ：B = m + s 预算下，低比特整数尾数 + s 位"移位兼容"离散 scale
   （每权重从 2^s 个 scale 档位中贪心选取使重建误差最小的档位）。
   - M3S2 = 3-bit 尾数 + 4 档 scale（5-bit 预算，对齐 INT5）
   - M2S2 = 2-bit 尾数 + 4 档 scale（4-bit 预算，对齐 INT4）
3. 指标：全模型线性层 L2 相对误差 + EVAL 困惑度（PPL）。

与论文一致的点：收益主要来自小权重分辨率提升（outlier 由高档位移容纳）。
环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch

from _common import EVAL_TEXTS, eval_perplexity, get_model_and_tokenizer, iter_linear_layers, report

SHIFTS_4 = [0, 1, 2, 3]  # s=2 → 4 档 scale（2^k）


def asiq_quantize(w, mantissa_bits, shifts=SHIFTS_4):
    """ASIQ 假量化：w: [out, in]。

    每权重：v = clamp(round(w / (Δ·2^k)))·Δ·2^k，k 从 shifts 中贪心选取使 |w-v| 最小。
    Δ 为共享 base step（阵列级）。
    """
    qmax = 2 ** (mantissa_bits - 1) - 1
    qmin = -(2 ** (mantissa_bits - 1))
    absmax = w.abs().max().clamp_min(1e-8)
    # base step：最大 shift 下能覆盖 absmax
    base_step = absmax / (qmax * (2 ** max(shifts)))
    best = None
    for k in shifts:
        step = base_step * (2 ** k)
        q = (w / step).round().clamp(qmin, qmax) * step
        err = (q - w).abs()
        if best is None:
            best = q, err
        else:
            mask = err < best[1]
            best = (torch.where(mask, q, best[0]), torch.where(mask, err, best[1]))
    return best[0]


def uniform_quant(w, bits):
    qmax = 2 ** (bits - 1) - 1
    qmin = -(2 ** (bits - 1))
    step = w.abs().max().clamp_min(1e-8) / qmax
    return (w / step).round().clamp(qmin, qmax) * step


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    n_params = sum(p.numel() for p in model.parameters())

    cfg_fp32_ppl = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[eval] FP32 PPL = {cfg_fp32_ppl:.3f}  ({time.time()-t0:.0f}s)")

    rows_err = [["格式", "平均 L2 相对误差", "vs INT 同预算"]]
    # —— 误差对比（全部线性层，先取前 6 层做代表） ——
    test_layers = []
    for name, mod in iter_linear_layers(model):
        test_layers.append((name, mod))
        if len(test_layers) >= 6:
            break
    ref = {name: mod.weight.data.clone() for name, mod in test_layers}

    for tag, fn in [
        ("INT4(阵列级)", lambda w: uniform_quant(w, 4)),
        ("ASIQ M2S2(4bit)", lambda w: asiq_quantize(w, 2)),
        ("INT5(阵列级)", lambda w: uniform_quant(w, 5)),
        ("ASIQ M3S2(5bit)", lambda w: asiq_quantize(w, 3)),
    ]:
        errs = []
        for name, mod in test_layers:
            w = ref[name]
            w_q = fn(w.float())
            errs.append(((w_q - w) ** 2).sum().sqrt() / (w ** 2).sum().sqrt())
        m = torch.stack(errs).mean().item()
        rows_err.append([tag, f"{m*100:.4f}%", "—"])

    report("线性层 L2 相对误差（前 6 层代表）", rows_err)

    # —— 全模型 PPL：INT4 vs ASIQ M2S2 ——
    rows_ppl = [["配置", "PPL", "相对 FP32"]]
    rows_ppl.append(["FP32", f"{cfg_fp32_ppl:.2f}", "1.00x"])

    for tag, fn in [("INT4(阵列级)", lambda w: uniform_quant(w, 4)),
                    ("ASIQ M2S2(4bit)", lambda w: asiq_quantize(w, 2))]:
        saved = {name: mod.weight.data.clone() for name, mod in iter_linear_layers(model)}
        for name, mod in iter_linear_layers(model):
            mod.weight.data.copy_(fn(saved[name].float()).to(mod.weight.dtype))
        ppl = eval_perplexity(model, tok, EVAL_TEXTS)
        for name, mod in iter_linear_layers(model):
            mod.weight.data.copy_(saved[name])
        rows_ppl.append([tag, f"{ppl:.2f}", f"{ppl/cfg_fp32_ppl:.2f}x"])
        print(f"[ppl] {tag}: {ppl:.2f} ({time.time()-t0:.0f}s)", flush=True)

    report("全模型困惑度（EVAL 8 句）", rows_ppl)
    print(f"[done] 总耗时 {time.time()-t0:.0f}s；模型参数量 {n_params/1e6:.0f}M")


if __name__ == "__main__":
    main()
