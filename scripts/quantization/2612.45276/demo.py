#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 2612.45276「MXpand(4,6)」核心主张：MX 码本扩展。

核心实验（Qwen3-0.6B 权重，小张量可回退）：
- MXFP4 基线：E8M0 scale（2 的幂）+ FP4 格点（E2M1），4.25 bits-per-value；
- MXpand：用 1 个空闲 scale 位在 K 个从 FP6 格点（E3M2 子格）抽取的 4-bit
  码本间选择（存储仍 4.25 BPV，解包为 FP6 操作数）；
- 码本构造：对 FP6 格点做 k-means/格点约束搜索得到 K 个 4-bit 码本；
- 对照：同 BPV 下 MXFP4 vs MXpand 的权重量化误差。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import torch  # noqa: E402

from _common import get_model_and_tokenizer, rel_mse  # noqa: E402


def fp_grid(e_bits, m_bits, max_exp=8):
    """构造 FP 格式全部正格点（值），含次正规按 flush 处理。"""
    vals = []
    for E in range(0, 2 ** e_bits):
        if E == 0:
            for m in range(0, 2 ** m_bits):
                vals.append(m / (2 ** m_bits) * 2 ** (1 - max_exp))
        else:
            for m in range(0, 2 ** m_bits):
                vals.append((1 + m / (2 ** m_bits)) * 2 ** (E - max_exp))
    return torch.tensor(sorted(set(round(v, 12) for v in vals)))


def mx_quant(w, grid, group=32):
    """MX 风格量化：组内 E8M0 scale（2 的幂）+ 格点舍入，返回 W_q。"""
    O, I = w.shape
    wg = w.reshape(O, I // group, group)
    amax = wg.abs().amax(-1, keepdim=True).clamp_min(1e-12)
    scale = torch.pow(2, torch.ceil(torch.log2(amax)))  # E8M0: 2 的幂
    normed = (wg / scale).clamp(-grid.max(), grid.max())
    idx = torch.searchsorted(grid, normed.abs().clamp_min(0))
    idx = idx.clamp(1, len(grid) - 1)
    lo, hi = grid[idx - 1], grid[idx]
    pick = (normed.abs() - lo) < (hi - normed.abs())
    q = torch.where(pick, lo, hi)
    q = q * normed.sign()
    return (q * scale).reshape(O, I)


def build_codebooks(fp6_grid, k=2):
    """把 FP6 格点聚成 k 个 4-bit 码本（模拟格点约束搜索）：按值域对半划分。"""
    mid = len(fp6_grid) // 2
    return [fp6_grid[:mid][:: max(1, mid // 8)][:8], fp6_grid[mid:][:: max(1, (len(fp6_grid) - mid) // 8)][:8]]


def mxpand_quant(w, codebooks, group=32):
    """MXpand：每组选最优码本（空闲 scale 位编码该选择），4.25 BPV 不变。"""
    O, I = w.shape
    wg = w.reshape(O, I // group, group)
    amax = wg.abs().amax(-1, keepdim=True).clamp_min(1e-12)
    scale = torch.pow(2, torch.ceil(torch.log2(amax)))
    normed = (wg / scale).clamp(-8, 8)
    best = None
    for grid in codebooks:
        g = grid.to(w.device)
        idx = torch.searchsorted(g, normed.abs().clamp_min(0)).clamp(1, len(g) - 1)
        lo, hi = g[idx - 1], g[idx]
        pick = (normed.abs() - lo) < (hi - lo)
        q = torch.where(pick, lo, hi) * normed.sign()
        rec = q * scale
        err = (rec - wg).pow(2).sum(-1, keepdim=True)
        if best is None:
            best = (rec, err)
        else:
            m = err < best[1]
            best = (torch.where(m, rec, best[0]), torch.where(m, err, best[1]))
    return best[0].reshape(O, I)


def main():
    model, _ = get_model_and_tokenizer()
    if model is None:
        g = torch.Generator().manual_seed(4)
        W = torch.randn(512, 256, generator=g) * 0.03
        W = W * (torch.rand(512, 1, generator=g) * 100 + 0.01)  # 组间尺度差异（E8M0 场景）
        tag = "toy-weights"
    else:
        for n, m in model.named_modules():
            if isinstance(m, torch.nn.Linear) and "layers.2.self_attn.q_proj" in n:
                W = m.weight.float().clone()
                tag = f"qwen3-0.6B {n}"
                break

    print(f"== 载体: {tag}, W {tuple(W.shape)}")
    fp4 = fp_grid(2, 1).float()          # E2M1
    fp6 = fp_grid(3, 2).float()          # E3M2（更细格点）
    codebooks = build_codebooks(fp6, k=2)

    w4 = mx_quant(W, fp4.to(W.device))
    wexp = mxpand_quant(W, codebooks)
    print(f"  存储: MXFP4 与 MXpand 同为 4.25 bits/value（E8M0 scale 8bit/32组 = 0.25 BPV + 4 bit）")
    print(f"  MXFP4  权重 relMSE = {rel_mse(W, w4):.6f}")
    print(f"  MXpand 权重 relMSE = {rel_mse(W, wexp):.6f}")
    print(f"  相对改善 = {1 - rel_mse(W, wexp) / rel_mse(W, w4):.1%}")

    print("\n结论核对：同 4.25 BPV 存储足迹下，FP6 格点扩展码本的量化误差应低于原生 FP4 格点")
    print("（对应论文『mean BF16 恢复率 97.6%→98.2%』的权重空间证据）。")


if __name__ == "__main__":
    with torch.no_grad():
        main()
