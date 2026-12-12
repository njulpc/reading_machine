#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.15379《FR-FP4: Designing a Fault-Resilient FP4 Quantization for LLMs》。

复现内容（以 Qwen3-0.6B 为目标模型的假量化 CPU 复现）：
1. FP4(E2M1) 权重量化：分组 absmax scale，scale 分别取
   - E8M0（仅 2 的幂，模拟最廉价的 FP4 基线，脆弱性来源）
   - FP16（高精度 scale，FR-FP4 g_FP16）
   - E4M3（FP8 scale，FR-FP4 g_E4M3）
2. FR-FP4 的行级 z-score outlier 感知分组：行 absmax 的 z-score>tau(=6) 的行
   用细粒度分组(g=16)，其余用粗分组(g=128 或 64)。
3. 位翻转故障注入：对量化后权重按比例 f∈{0.1%,1%,3%} 随机取负
   （FP4 编码中符号位翻转 = 数值取负，与论文 MSB 符号位翻转模型一致）。
4. 以 teacher-forcing 困惑度(PPL)与相对困惑度 R_ppl=1/PPL 评估各配置的容错性。

环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch

from _common import (EVAL_TEXTS, eval_perplexity, fp4_grid_quantize_tensor,
                     get_model_and_tokenizer, iter_linear_layers, report)

TAU = 6.0            # 论文行级 z-score 阈值
FAULT_RATES = [0.001, 0.01, 0.03]
E2M1_MAX = 6.0       # E2M1 最大可表示值（含 subnormal 的完整网格最大值）


def e4m3_quantize(x):
    """把 scale 张量假量化到 E4M3 网格（3-bit 尾数，最大 448）。"""
    x = x.clamp(-448.0, 448.0)
    mag = x.abs()
    # 2^e <= mag < 2^(e+1)，尾数保留 3 bit
    e = torch.floor(torch.log2(mag.clamp_min(1e-12)))
    e = e.clamp(-6, 8)
    base = torch.pow(2.0, e)
    frac = mag / base                       # [1,2)
    frac_q = torch.round(frac * 8.0) / 8.0  # 3-bit 尾数
    frac_q = frac_q.clamp(1.0, 1.875)
    mag_q = frac_q * base
    # flush subnormal 以下
    mag_q = torch.where(mag < 2 ** -6, torch.zeros_like(mag_q), mag_q)
    return mag_q * x.sign()


def fp4_weight_quant(w, group_size, scale_kind, tau=TAU, fine_group=16):
    """FP4(E2M1) 假量化。

    scale_kind: "e8m0" | "fp16" | "e4m3"
    对 "fp16"/"e4m3" 启用 FR-FP4 的行级 outlier 感知分组：
    行 absmax 的 z-score > tau 的行用 fine_group，其余用 group_size。
    """
    out = w.shape[0]
    coarse = group_size

    def q_with_gs(mat, gs):
        pad = (gs - mat.shape[1] % gs) % gs
        wp = torch.nn.functional.pad(mat, (0, pad))
        groups = wp.reshape(wp.shape[0], -1, gs)
        scale = groups.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8) / E2M1_MAX
        if scale_kind == "e8m0":
            scale = torch.pow(2.0, torch.round(torch.log2(scale)))
        elif scale_kind == "e4m3":
            scale = e4m3_quantize(scale)
        q = fp4_grid_quantize_tensor(groups / scale) * scale
        return q.reshape(wp.shape[0], -1)[:, : mat.shape[1]]

    if scale_kind == "e8m0":
        return q_with_gs(w, coarse)

    # FR-FP4：行级 z-score outlier 检测
    row_absmax = w.abs().amax(dim=1)
    mu, sd = row_absmax.mean(), row_absmax.std().clamp_min(1e-12)
    z = (row_absmax - mu) / sd
    outlier_rows = z > tau
    if outlier_rows.any():
        w_fine = q_with_gs(w[outlier_rows], fine_group)
        w_coarse = q_with_gs(w[~outlier_rows], coarse)
        w_q = torch.empty_like(w)
        w_q[outlier_rows] = w_fine
        w_q[~outlier_rows] = w_coarse
        return w_q
    return q_with_gs(w, coarse)


def inject_sign_flips(w_q, frac, gen):
    """按 frac 比例随机取反（= FP4 符号位翻转）。"""
    mask = torch.rand(w_q.shape, generator=gen) < frac
    return torch.where(mask, -w_q, w_q)


def main():
    torch.manual_seed(0)
    gen = torch.Generator().manual_seed(1234)
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] Qwen3-0.6B loaded in {time.time()-t0:.1f}s", flush=True)

    # 备份原始权重
    originals = {n: m.weight.data.clone() for n, m in iter_linear_layers(model)}
    n_lin = len(originals)
    print(f"[info] {n_lin} 个 Linear 层参与量化", flush=True)

    # FP32 基线
    ppl_fp32 = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[baseline] FP32 PPL = {ppl_fp32:.4f}  (R_ppl = {1/ppl_fp32:.5f})", flush=True)

    configs = [
        ("fp4_e8m0(基线,g128)", dict(group_size=128, scale_kind="e8m0")),
        ("fr-fp4 g_FP16(16+128,FP16 scale)", dict(group_size=128, scale_kind="fp16")),
        ("fr-fp4 g_E4M3(16+64,E4M3 scale)", dict(group_size=64, scale_kind="e4m3")),
    ]

    rows = [["配置", "故障率", "PPL", "PPL/FP32", "R_ppl(=1/PPL)"]]
    for cname, kw in configs:
        # 无故障
        tq = time.time()
        n_out = 0
        for name, mod in iter_linear_layers(model):
            w_q = fp4_weight_quant(originals[name], **kw)
            mod.weight.data.copy_(w_q)
            n_out += int(kw.get("scale_kind") != "e8m0" and 0)
        ppl = eval_perplexity(model, tok, EVAL_TEXTS)
        rows.append([cname, "0%", f"{ppl:.3f}", f"{ppl/ppl_fp32:.4f}", f"{1/ppl:.5f}"])
        print(f"[run] {cname} 无故障 PPL={ppl:.3f} ({time.time()-tq:.0f}s)", flush=True)
        # 故障注入
        for f in FAULT_RATES:
            for name, mod in iter_linear_layers(model):
                w_q = fp4_weight_quant(originals[name], **kw)
                w_q = inject_sign_flips(w_q, f, gen)
                mod.weight.data.copy_(w_q)
            ppl = eval_perplexity(model, tok, EVAL_TEXTS)
            rows.append([cname, f"{f*100:.1f}%", f"{ppl:.3f}", f"{ppl/ppl_fp32:.4f}", f"{1/ppl:.5f}"])
            print(f"[run] {cname} f={f*100:.1f}% PPL={ppl:.3f}", flush=True)

    # 恢复原始权重
    for name, mod in iter_linear_layers(model):
        mod.weight.data.copy_(originals[name])

    print(f"\n[total] {time.time()-t0:.0f}s")
    report("FR-FP4 复现结果（Qwen3-0.6B，CPU 假量化）", rows)


if __name__ == "__main__":
    main()
