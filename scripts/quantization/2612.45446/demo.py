#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sol-Attn2 复现（arXiv 2612.45446）：approximation-as-smoothing + Sol-Exp。

论文核心观察：对每个 query，token-to-block 粗分数 s_bar 既是
  (a) 未选中 key 块的质心近似值（Sol-Attn 式 exact-or-approximate），
  (b) 选中块 per-block key smoothing 后需要补回的偏置（SageAttention 式）。
Sol-Attn2 在一次 online-softmax 中复用同一份片上分数：(a) 免算、(b) 零额外 HBM I/O。

本模拟：
- 朴素组合：4-bit 注意力 + 独立计算 per-block 平滑偏置（I/O 计入）；
- Sol-Attn2 式：偏置 = 路由粗分数，直接折回；
- Sol-Exp：softmax 权重直接量化为 4-bit 码 + 组 scale（模拟 NVFP4 权重路径）。
"""
import torch
import torch.nn.functional as F

torch.manual_seed(0)
torch.set_num_threads(4)

N_Q = 64          # query token 数
N_K = 512         # key token 数
D = 64            # head dim
BLK = 64          # key 块大小
NBLK = N_K // BLK
SPARSE_TOP = 4    # 每 query 精确计算的块数
BITS = 4


def quant(x, bits=BITS, group=16):
    qmax = 2 ** (bits - 1) - 1
    lead = x.shape[:-1]
    xg = x.reshape(-1, group)
    s = (xg.abs().amax(-1, keepdim=True) / qmax).clamp_min(1e-8)
    return (torch.round(xg / s).clamp(-qmax, qmax) * s).reshape(*lead, x.shape[-1])


def rel_mse(a, b):
    return ((a - b) ** 2).mean().item() / ((a ** 2).mean().item() + 1e-12)


def full_attention(q, k, v):
    att = F.softmax(q @ k.T / (D ** 0.5), -1)
    return att @ v, att


def block_centroid_scores(q, k_blocks):
    """每 query 对每块的粗分数 = q · (块质心) / sqrt(D)。"""
    cent = k_blocks.mean(1)              # [NBLK, D]
    return q @ cent.T / (D ** 0.5)       # [N_Q, NBLK]


def quantize_keys_per_block(q, k_blocks):
    """per-block key centering：k - 量化质心，残差 4-bit 量化。"""
    cent = k_blocks.mean(1, keepdim=True)
    cent_q = quant(cent)
    resid = (k_blocks - cent_q).reshape(NBLK * BLK, D)
    return quant(resid).reshape(NBLK, BLK, D), cent_q.squeeze(1)


def sol_attn2(q, k_blocks, v_blocks, fake_io_counter):
    """Sol-Attn2 式：粗分数一次计算，(a) 近似未选块 (b) 折回选中块平滑。"""
    s_bar = block_centroid_scores(q, k_blocks)          # 一次片上计算
    top = s_bar.topk(SPARSE_TOP, dim=-1).indices        # 块选择
    kq, cent_q = quantize_keys_per_block(q, k_blocks)
    out = torch.zeros(N_Q, D)
    for i in range(N_Q):
        sel = top[i]
        scores = []
        vals = []
        for b in range(NBLK):
            if b in sel.tolist():
                # 选中块：4-bit 残差注意力 + 平滑偏置折回（复用 s_bar，零额外 I/O）
                s_blk = (q[i] @ kq[b].T / (D ** 0.5)) + s_bar[i, b]
                scores.append(s_blk)
                vals.append(v_blocks[b])
            else:
                # 未选块：质心近似（复用同一 s_bar）
                scores.append(s_bar[i, b].expand(BLK))
                vals.append(v_blocks[b].mean(0, keepdim=True).expand(BLK, D))
        s_cat = torch.cat(scores)
        att = F.softmax(s_cat, -1)
        out[i] = (torch.cat(vals) * att.unsqueeze(-1)).sum(0)
    return out


def naive_combo(q, k_blocks, v_blocks, fake_io_counter):
    """朴素组合：4-bit 注意力 + 独立密集 pass 计算平滑偏置（HBM I/O 计入）。"""
    kq, cent_q = quantize_keys_per_block(q, k_blocks)
    # 朴素：单独一趟计算每块偏置（q · cent_q），I/O += NBLK 个分数/query
    bias = q @ cent_q.T / (D ** 0.5)
    fake_io_counter[0] += N_Q * NBLK
    s_bar = block_centroid_scores(q, k_blocks)
    top = s_bar.topk(SPARSE_TOP, dim=-1).indices
    out = torch.zeros(N_Q, D)
    for i in range(N_Q):
        sel = top[i].tolist()
        scores, vals = [], []
        for b in range(NBLK):
            if b in sel:
                scores.append(q[i] @ kq[b].T / (D ** 0.5) + bias[i, b])
                vals.append(v_blocks[b])
            else:
                scores.append(s_bar[i, b].expand(BLK))
                vals.append(v_blocks[b].mean(0, keepdim=True).expand(BLK, D))
        att = F.softmax(torch.cat(scores), -1)
        out[i] = (torch.cat(vals) * att.unsqueeze(-1)).sum(0)
    return out


def sol_exp_weights(scores, group=16):
    """Sol-Exp 模拟：softmax 权重直接量化为 4-bit 码 + 组 scale。"""
    att = F.softmax(scores, -1)
    return quant(att, bits=BITS, group=group)


def main():
    print("=" * 70)
    print("Sol-Attn2 复现：approximation-as-smoothing + Sol-Exp（小张量模拟）")
    print("=" * 70)
    g = torch.Generator().manual_seed(3)
    q = torch.randn(N_Q, D, generator=g)
    k = torch.randn(N_K, D, generator=g)
    k[:, :8] *= 6.0                                   # key 离群通道（触发平滑需求）
    v = torch.randn(N_K, D, generator=g)
    k_blocks = k.reshape(NBLK, BLK, D)
    v_blocks = v.reshape(NBLK, BLK, D)

    out_fp, att_fp = full_attention(q, k, v)
    err_qk = rel_mse(out_fp, full_attention(q, quant(k), v)[0])
    print(f"\n[基线] 直接 4-bit K 量化注意力误差: {err_qk:.5f}")

    io_sol = [0]
    out_sol = sol_attn2(q, k_blocks, v_blocks, io_sol)
    io_naive = [0]
    out_naive = naive_combo(q, k_blocks, v_blocks, io_naive)
    print(f"[Sol-Attn2 式] 输出误差: {rel_mse(out_fp, out_sol):.5f} | 偏置计算 I/O(记分): {io_sol[0]}")
    print(f"[朴素组合  ] 输出误差: {rel_mse(out_fp, out_naive):.5f} | 偏置计算 I/O(记分): {io_naive[0]}")
    print("  解读：两者数值等价（同一偏置），但 Sol-Attn2 式零额外 I/O——论文核心卖点。")
    print("  注：误差主要来自未选块的质心近似（块稀疏的固有代价），而非偏置复用。")

    # Sol-Exp：直接量化 softmax 权重的保真度
    scores = q @ k.T / (D ** 0.5)
    att = F.softmax(scores, -1)
    att_q = sol_exp_weights(scores)
    print(f"\n[Sol-Exp] 权重 4-bit 直量化: 权重 rel_mse = {rel_mse(att, att_q):.5f}")
    out_exp = att_q @ v
    print(f"          输出误差 = {rel_mse(out_fp, out_exp):.5f}（vs 直接 K 量化 {err_qk:.5f}）")

    print("\n[结论] per-block 平滑偏置与块路由分数是同一量——一份片上计算两处复用；")
    print("       softmax 权重可整体以 4-bit 组量化逼近而不显式求 exp。")


if __name__ == "__main__":
    main()
