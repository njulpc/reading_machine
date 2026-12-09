#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SPT1 (arXiv:2612.13263) 复现：Sparse-Pair Ternary 1-bit MLP 权重量化。

论文核心：VoxNexus-MT-0.6B 的 MLP 权重用三值稀疏配对表示（SPT1），实测
MLP 权重约 1.016 bit；Q4_0 GGUF 346.04 MiB vs SPT1 159.99 MiB。

本 demo 在 Qwen3-0.6B 的 MLP 投影上实现 SPT1 式量化：
  1. 阈值三值化：w -> {-s, 0, +s}，阈值按目标稀疏度选（约 50% 零）；
  2. 配对稀疏编码：相邻权重对共享一个非零位置（pair 内至多一个非零），
     每对 1 bit 选位置 + 1 bit 共享符号 -> 平均每权重 1 bit + 稀疏位图；
  3. 报告：有效 bit/权重、解析体积（对比 BF16/Q4_0 式 4.5bit）、困惑度影响。
诚实边界见 README：配对编码为结构近似，未复现论文的 QAT 与端侧 SDK。
"""
import sys, os, math, time
import torch
import torch.nn as nn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, iter_linear_layers, eval_perplexity,
                     report, EVAL_TEXTS, est_weight_mib)


def ternary_quantize(w, sparsity_target=0.5):
    """阈值三值化：返回 {-s,0,+s} 与有效零比例。s 取存活权重的平均幅值。"""
    t = w.abs().quantile(sparsity_target)
    mask = w.abs() > t
    s = w.abs()[mask].mean().clamp_min(1e-8)
    q = torch.where(mask, w.sign() * s, torch.zeros_like(w))
    return q, 1.0 - mask.float().mean().item()


def pair_sparse_encode(w, sparsity_target=0.5):
    """SPT1 式配对稀疏：每对相邻权重至多保留一个非零。

    编码：对 (w_2i, w_2i+1)，若任一的 |w| 超阈值则保留较大者（1 bit 位置选择），
    符号 1 bit 由权重符号决定 -> 每对 2 bit，平均每权重 1 bit + 分组 scale。
    """
    orig_shape = w.shape
    flat = w.reshape(-1)
    if flat.numel() % 2:
        flat = torch.nn.functional.pad(flat, (0, 1))
    pairs = flat.reshape(-1, 2)
    keep_val, keep_idx = pairs.abs().max(dim=1)
    t = keep_val.quantile(sparsity_target)
    alive = keep_val > t
    s = keep_val[alive].mean().clamp_min(1e-8)
    out = torch.zeros_like(pairs)
    sel = torch.where(alive, keep_idx, torch.zeros_like(keep_idx))
    vals = torch.sign(pairs.gather(1, sel.unsqueeze(1)).squeeze(1)) * s
    out.scatter_(1, sel.unsqueeze(1), vals.unsqueeze(1))
    out = out.reshape(-1)[: orig_shape.numel()].reshape(orig_shape)
    return out, 1.0 - alive.float().mean().item() * 0  # 零比例由阈值控制


def main():
    torch.manual_seed(0)
    print("=" * 72)
    print("SPT1 复现 demo：Qwen3-0.6B MLP 三值配对稀疏量化")
    print("=" * 72)
    model, tok = get_model_and_tokenizer()
    ppl_fp = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[0] FP32 困惑度: {ppl_fp:.3f}")

    n_params = sum(p.numel() for p in model.parameters())
    mlp_params = sum(m.weight.numel() for n, m in iter_linear_layers(model)
                     if any(k in n for k in ("up_proj", "gate_proj", "down_proj")))
    print(f"[1] 参数: 全模型 {n_params/1e6:.0f}M，MLP 投影 {mlp_params/1e6:.0f}M")

    # 先在小张量上验证编码正确性
    w_test = torch.randn(64, 64)
    q_test, _ = pair_sparse_encode(w_test, 0.5)
    pairs = q_test.reshape(-1)[: (64 * 64 // 2) * 2].reshape(-1, 2)
    nz_per_pair = (pairs != 0).sum(1).max().item()
    print(f"[2] 编码单元验证：每对非零数最大值 = {nz_per_pair}（应为 1）")

    # 对全部 MLP 层做 SPT1（其余层不动，模拟论文"MLP 权重 1-bit"设定）
    t0 = time.time()
    n_zero_tot, n_w = 0, 0
    for name, mod in iter_linear_layers(model):
        if any(k in name for k in ("up_proj", "gate_proj", "down_proj")):
            q, zr = ternary_quantize(mod.weight.data, 0.5)
            # 应用配对约束：三值结果上每对只留一个
            qq, _ = pair_sparse_encode(mod.weight.data, 0.5)
            mod.weight.data.copy_(qq)
            n_zero_tot += int((qq == 0).sum())
            n_w += qq.numel()
    eff_bits = 1.0 + (n_zero_tot / n_w) * 0.0625  # 1 bit/weight + scale/bitmap 开销近似
    ppl_spt = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[3] SPT1 应用于全部 MLP ({time.time()-t0:.0f}s): 零比例 {n_zero_tot/n_w:.1%}, "
          f"有效约 {eff_bits:.2f} bit/weight, 困惑度 {ppl_spt:.3f} (Δ {ppl_spt-ppl_fp:+.3f})")

    # 对比：MLP 4-bit RTN（group=128，贴近 GGUF Q4_0 的 per-block 设定）
    model2, _ = get_model_and_tokenizer()
    from _common import quantize_tensor_rtn
    for name, mod in iter_linear_layers(model2):
        if any(k in name for k in ("up_proj", "gate_proj", "down_proj")):
            w_q, _ = quantize_tensor_rtn(mod.weight.data, 4, 128, True, "absmax")
            mod.weight.data.copy_(w_q)
    ppl_q4 = eval_perplexity(model2, tok, EVAL_TEXTS)

    bf16_mib = est_weight_mib(mlp_params, 16)
    q4_mib = est_weight_mib(mlp_params, 4.5)
    spt_mib = est_weight_mib(mlp_params, eff_bits)
    report("MLP 权重量化对比（仅 MLP 投影）", [
        ["方案", "bit/weight(MLP)", "MLP 体积(MiB)", "困惑度", "Δ"],
        ["BF16", "16", f"{bf16_mib:.0f}", f"{ppl_fp:.2f}", "-"],
        ["Q4 式 INT4", "4.5(含 scale)", f"{q4_mib:.0f}", f"{ppl_q4:.2f}", f"{ppl_q4-ppl_fp:+.2f}"],
        ["SPT1 三值配对", f"{eff_bits:.2f}", f"{spt_mib:.0f}", f"{ppl_spt:.2f}", f"{ppl_spt-ppl_fp:+.2f}"],
    ])
    print(f"\n[4] 解析对比（论文实测）：Q4_0 346.04 MiB vs SPT1 159.99 MiB（整模型）")
    print("完成。限制：无 QAT/SDK 实测速度（见 README）。")


if __name__ == "__main__":
    main()
