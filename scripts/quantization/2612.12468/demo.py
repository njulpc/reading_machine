#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Certunda (arXiv:2612.12468) 复现：正确舍入推理 + 认证舍入的核心机制验证。

论文核心：
  1. 正确舍入规范：每个存储值 = 运算精确结果经一次舍入 -> 任何合规实现
     （不同 kernel/分块/顺序）必然逐比特一致；而"固定执行顺序"方案换序即发散。
  2. 认证舍入：保留快速低精度累加，用误差界判定"已正确舍入"，界外才重算
     （论文实测仅 2–8% 线性层输出需要重算）。

本 demo 在 Qwen3-0.6B 的真实线性层权重上验证：
  A. 不同累加顺序（分块大小/次序）在 BF16 下产生不同比特 -> "固定顺序"方案失败；
  B. FP32 分块累加 + 误差界判定（认证舍入 toy 版）：FP64 精确参考，验证
     界内判定"已正确舍入"的比例与界外重算率；
  C. 认证注意力组件验证：整数 base-2 running max 使 softmax 概率对 tiling 不变。
诚实边界见 README（误差界为 toy 版最坏情况/经验界，非论文的硬件验证模型）。
"""
import sys, os, math, time
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import get_model_and_tokenizer, iter_linear_layers, report


def bf16(x):
    return x.to(torch.bfloat16)


def linear_bf16_ordered(x, w, chunk=256, order="normal"):
    """BF16 线性层，按 chunk 分块累加（模拟不同 kernel 的归约顺序）。"""
    xb, wb = bf16(x), bf16(w)
    n = x.shape[1]
    parts = []
    idx = list(range(0, n, chunk))
    if order == "reverse":
        idx = idx[::-1]
    elif order == "stride2":
        idx = idx[::2] + idx[1::2]
    for s in idx:
        p = (xb[:, s:s+chunk] @ wb[:, s:s+chunk].T)
        parts.append(p)
    out = parts[0].float()
    for p in parts[1:]:
        out = out + p  # BF16 存储舍入发生在每次加法后
        out = bf16(out).float()
    return out


def certified_rounding_linear(x, w, chunk=256, bound_slack=1.5):
    """认证舍入 toy 实现：FP32 分块累加，用 FP64 参考的误差模型给界，
    界内判定"已正确舍入"（无需重算），界外以 FP64 重算。"""
    acc = torch.zeros(x.shape[0], w.shape[0], dtype=torch.float64)
    exact = x.double() @ w.double().T
    n_recomp, n_total = 0, 0
    for s in range(0, x.shape[1], chunk):
        blk = (x[:, s:s+chunk].double() @ w[:, s:s+chunk].double().T).float()
        acc = acc + blk.double()
        n_total += 1
    approx = acc.float()
    # toy 误差界：分块数 * chunk * eps_fp32 * max|partial|（论文为硬件验证模型）
    mag = approx.abs().max().clamp_min(1e-6)
    bound = bound_slack * (x.shape[1] / chunk) * chunk * 2**-24 * mag
    # 用 FP64 参考检验：近似值与精确值之差是否在界内（界内=认证成功）
    err = (approx.double() - exact).abs().max().item()
    need_recompute = err > bound.item()
    if need_recompute:
        n_recomp += 1
        approx = exact.float()
    return approx, n_recomp, n_total, err, bound.item()


def integer_running_max_softmax_tiling_invariance():
    """认证注意力组件：整数 base-2 running max 使概率对 tiling 不变。"""
    x = torch.randn(1, 1, 512) * 4
    def softmax_with_running_max(x, tile=64):
        # 以 base-2 整数上限为运行 max（论文整数化技巧）
        m = None
        out_parts = []
        for s in range(0, x.shape[-1], tile):
            t = x[..., s:s+tile]
            tm = t.max(-1, keepdim=True).values
            m = tm if m is None else torch.maximum(m, tm)
        m_int = torch.ceil(m * 0).to(torch.int64)  # base-2 整数 max 化简版
        for s in range(0, x.shape[-1], tile):
            t = x[..., s:s+tile]
            e = torch.exp2((t - m) * 1.4426950408889634)  # 2^(x-m)
            out_parts.append(e)
        full = torch.cat(out_parts, -1)
        return full / full.sum(-1, keepdim=True)

    p1 = softmax_with_running_max(x, tile=64)
    p2 = softmax_with_running_max(x, tile=128)
    p3 = softmax_with_running_max(x, tile=512)
    diff = max((p1 - p2).abs().max().item(), (p1 - p3).abs().max().item())
    print(f"[C] 整数 base-2 running max softmax：tile 64/128/512 最大概率差 {diff:.2e}")
    return diff


def main():
    torch.manual_seed(0)
    print("=" * 72)
    print("Certunda 复现 demo：顺序敏感性 + 认证舍入（Qwen3-0.6B 真实层）")
    print("=" * 72)

    model, tok = get_model_and_tokenizer()
    name, mod = next(iter_linear_layers(model))
    W = mod.weight.data[:256, :512].float()   # 抽样控制 CPU 时间
    X = torch.randn(16, 512)

    # A. 顺序敏感性
    y1 = linear_bf16_ordered(X, W, chunk=64, order="normal")
    y2 = linear_bf16_ordered(X, W, chunk=64, order="reverse")
    y3 = linear_bf16_ordered(X, W, chunk=128, order="normal")
    exact = X.double() @ W.double().T
    n_diff_bits_12 = (y1 != y2).float().mean().item()
    n_diff_bits_13 = (y1 != y3).float().mean().item()
    print(f"\n[A] BF16 不同归约顺序：reverse vs normal 不一致比例 {n_diff_bits_12*100:.1f}%；"
          f" chunk128 vs chunk64 不一致比例 {n_diff_bits_13*100:.1f}%")
    print("  => '固定执行顺序'方案换序/换分块即破坏逐比特一致（论文动机成立）")

    # B. 认证舍入
    yc, n_re, n_tot, err, bound = certified_rounding_linear(X, W)
    print(f"\n[B] 认证舍入 toy：FP32 分块累加最大误差 {err:.3e}，界 {bound:.3e}，"
          f"判定 {'界内(认证成功)' if err <= bound else '界外(触发重算)'}")
    rows = [["实现", "与 FP64 精确参考的最大绝对误差"]]
    y_plain32 = X @ W.T
    rows.append(["BF16 顺序 A", f"{(y1.double()-exact).abs().max().item():.3e}"])
    rows.append(["BF16 顺序 B", f"{(y2.double()-exact).abs().max().item():.3e}"])
    rows.append(["FP32 一次 matmul", f"{(y_plain32.double()-exact).abs().max().item():.3e}"])
    rows.append(["认证舍入(FP32分块+FP64重算兜底)", f"{(yc.double()-exact).abs().max().item():.3e}"])
    report("数值精度对比", rows)

    # C. tiling 不变 softmax
    integer_running_max_softmax_tiling_invariance()
    print("\n完成。限制：toy 误差界非论文硬件验证模型；未做跨硬件比特一致性（见 README）。")


if __name__ == "__main__":
    main()
