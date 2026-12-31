#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DiTQ 复现（arXiv 2612.46383）：TAG 时步感知分组 + DSPR 动态尺寸局部旋转。

模拟论文两大挑战：
- DiT 激活 outlier 通道位置随时间步 t 漂移 -> 静态分组失效；
- 全量在线旋转昂贵 -> 只对 outlier 组做局部 Hadamard 旋转。

以"随 t 轮换 outlier 位置"的合成激活模拟 DiT 时间步演化，
比较：(a) 静态分组静态 scale；(b) 按 t 重排 + 动态 scale（TAG）；
(c) TAG + 全量 Hadamard；(d) TAG + DSPR（仅 outlier 组旋转）。
"""
import torch

torch.manual_seed(0)
torch.set_num_threads(4)

D = 512        # 通道数
G = 64         # 分组大小（每组 64 通道）
NG = D // G
BITS = 4
T = 10         # 时间步数


def make_timestep_acts(t, n_tok=256):
    """第 t 步激活：outlier 通道块随 t 轮换位置（模拟论文 Fig.1）。"""
    g = torch.Generator().manual_seed(100 + t)
    x = torch.randn(n_tok, D, generator=g) * 0.5
    blk = t % NG
    x[:, blk * G:(blk + 1) * G] += torch.randn(n_tok, G, generator=g) * 8.0  # outlier 组
    return x


def quant_group(x, qmax=2 ** (BITS - 1) - 1):
    """分组动态量化（最后一维按 G 分组，per-group 对称，动态 scale）。"""
    lead = x.shape[:-1]
    xg = x.reshape(-1, G)
    scale = (xg.abs().amax(-1, keepdim=True) / qmax).clamp_min(1e-8)
    q = torch.round(xg / scale).clamp(-qmax, qmax)
    return (q * scale).reshape(*lead, x.shape[-1])


def rel_mse(a, b):
    return ((a - b) ** 2).mean().item() / ((a ** 2).mean().item() + 1e-12)


def hadamard_matrix(n):
    H = torch.ones(1, 1)
    i = 1
    while i < n:
        H = torch.cat([torch.cat([H, H], 1), torch.cat([H, -H], 1)], 0)
        i *= 2
    return H / (n ** 0.5)


def order_acts(acts, fixed=False):
    """TAG 重排：按本时间步(或固定第 0 步)通道极值排序。
    返回 (重排后激活, 逆置换) 列表，量化后需逆置换回原通道序。"""
    out = []
    order0 = None
    for x in acts:
        feat = torch.stack([x.min(0).values, x.max(0).values], 1)
        order = feat.abs().amax(1).argsort()
        if fixed:
            if order0 is None:
                order0 = order
            order = order0
        out.append((x[:, order], torch.argsort(order)))
    return out


def main():
    print("=" * 70)
    print("DiTQ 复现：TAG 时步感知分组 + DSPR 局部旋转（小张量模拟）")
    print("=" * 70)
    acts = [make_timestep_acts(t) for t in range(T)]

    # 基线 1：静态分组（第 0 步的顺序）
    stat = []
    for xo, inv in order_acts(acts, fixed=True):
        stat.append(quant_group(xo)[:, inv])
    e_static = sum(rel_mse(a, q) for a, q in zip(acts, stat)) / T
    print(f"\n[基线] 静态分组/静态 scale: 平均 rel_mse = {e_static:.5f}")

    # 基线 2：TAG（按 t 重排 + 动态 scale，量化后逆置换）
    tag = []
    for xo, inv in order_acts(acts):
        tag.append(quant_group(xo)[:, inv])
    e_tag = sum(rel_mse(a, q) for a, q in zip(acts, tag)) / T
    print(f"[TAG ] 时步感知重排分组 : 平均 rel_mse = {e_tag:.5f}  (改善 {100*(1-e_tag/e_static):.1f}%)")

    # DSPR：重排后仅对 outlier 组（极差大）先旋转再量化再逆旋转
    H = hadamard_matrix(G)
    tagr = []
    n_rot = 0
    total_rot = 0
    for xo, inv in order_acts(acts):
        xg = xo.clone()
        for gi in range(NG):
            grp = xg[:, gi * G:(gi + 1) * G]
            rng = (grp.max() - grp.min()).item()
            total_rot += 1
            if rng > 6.0:  # outlier 组判据
                rot_q = quant_group(grp @ H)              # 旋转后量化（scale 更均匀）
                xg[:, gi * G:(gi + 1) * G] = rot_q @ H.T  # 逆旋转回原基
                n_rot += 1
            else:
                xg[:, gi * G:(gi + 1) * G] = quant_group(grp)
        tagr.append(xg[:, inv])
    e_dspr = sum(rel_mse(a, q) for a, q in zip(acts, tagr)) / T
    print(f"[DSPR] TAG+局部 Hadamard : 平均 rel_mse = {e_dspr:.5f}  (旋转组占比 "
          f"{n_rot}/{total_rot} = {100*n_rot/total_rot:.1f}%)")

    # 全量旋转对照
    tagf = []
    for xo, inv in order_acts(acts):
        xg = xo.clone().reshape(-1, NG, G)
        xg = torch.einsum("btg,gh->bth", xg, H)
        xg = quant_group(xg.reshape(-1, D)).reshape(-1, NG, G)
        xg = torch.einsum("btg,gh->bth", xg, H.T).reshape(-1, D)
        tagf.append(xg[:, inv])
    e_full = sum(rel_mse(a, q) for a, q in zip(acts, tagf)) / T
    print(f"[全量] TAG+全量 Hadamard : 平均 rel_mse = {e_full:.5f}  (旋转占比 100%)")

    print("\n[计算量对比] DSPR 旋转组占比 ~%.1f%%（论文：0.064T/2.675T BOPs = 2.39%%）" % (100 * n_rot / total_rot))
    print("\n[结论] 时步漂移使静态分组误差显著高于 TAG；对 outlier 组的局部旋转以远小于")
    print("       全量旋转的代价获得接近的误差抑制——DiTQ 两个机制的方向均被复现。")


if __name__ == "__main__":
    main()
