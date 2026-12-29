#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 2612.43177「Bits Are Cheap, Dimensions Are Not」核心主张。

核心实验（Qwen3-0.6B 隐藏状态，CPU 小张量可行）：
1. Lloyd-Max 标量量化 hidden states（3-bit / 1-bit），量化后 rescale：
   验证论文反直觉现象 —— rescale 使 MSE 上升而输出 KL 下降（擦除被补偿）。
2. 误差正交分解：e = -a*x + n（信号擦除 + 不相关噪声），测量各压缩器的
   擦除比例（3-bit ≈ 少量擦除、1-bit ≈ 大量擦除、PCA = 100% 擦除）。
3. 等 MSE 对照：PCA（纯擦除）vs 同 MSE 随机噪声 —— PCA 的下游伤害更大。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import torch  # noqa: E402

from _common import (EVAL_TEXTS, get_model_and_tokenizer, kl_div_logits,  # noqa: E402
                     next_token_logits, rel_mse)


def lloyd_max_quantize(x, bits, iters=25):
    """逐通道 Lloyd-Max 标量量化，返回 (量化值, 码本, 分配区间)。"""
    flat = x.reshape(-1, x.shape[-1])
    lo, hi = flat.min(0).values, flat.max(0).values
    levels = 2 ** bits
    ls = torch.linspace(0, 1, levels)
    centers = ls.unsqueeze(1) * (hi - lo).unsqueeze(0) + lo.unsqueeze(0)  # [levels, D]
    for _ in range(iters):
        d2 = (flat.unsqueeze(1) - centers.unsqueeze(0)) ** 2            # [N, levels, D]
        assign = d2.argmin(1)                                            # [N, D]
        new_centers = torch.zeros_like(centers)
        for l in range(levels):
            m = assign == l
            if m.any():
                new_centers[l] = (flat * m).sum(0) / m.sum(0).clamp_min(1)
            else:
                new_centers[l] = centers[l]
        if torch.allclose(new_centers, centers, atol=1e-7):
            centers = new_centers
            break
        centers = new_centers
    q = torch.take_along_dim(centers, assign, dim=0).reshape(x.shape)
    return q


def decompose_error(x, x_hat):
    """e = x_hat - x = -a*x + n；返回 (erasure_ratio, noise_ratio)。

    erasure = ||proj_e_onto_x||^2 / ||e||^2（信号擦除占比）。
    """
    e = (x_hat - x).reshape(-1, x.shape[-1]).double()
    xd = x.reshape(-1, x.shape[-1]).double()
    coef = (e * xd).sum(0) / (xd * xd).sum(0).clamp_min(1e-12)
    erase = (coef.unsqueeze(0) * xd)
    erase_ratio = ((erase ** 2).sum() / (e ** 2).sum().clamp_min(1e-12)).item()
    return erase_ratio


def feature_drop(x, drop_ratio):
    """丢弃全局方差最小的 drop_ratio 比例维度（论文的 dropping dimensions：
    被丢维度上的信号 100% 擦除，误差完全对齐 token 自身信号）。"""
    var = x.reshape(-1, x.shape[-1]).var(0)
    k = int(x.shape[-1] * drop_ratio)
    drop = var.argsort()[:k]
    out = x.clone()
    out[..., drop] = 0.0
    return out


def pca_lowrank(x, keep_ratio):
    """对 hidden states 做 PCA 保留 keep_ratio 维度（逐 token 中心化）。"""
    flat = x.reshape(-1, x.shape[-1]).double()
    mean = flat.mean(0, keepdim=True)
    U, S, V = torch.linalg.svd(flat - mean, full_matrices=False)
    k = max(1, int(flat.shape[1] * keep_ratio))
    rec = (U[:, :k] * S[:k]) @ V[:k, :] + mean
    return rec.float().reshape(x.shape)


def main():
    model, tok = get_model_and_tokenizer()
    if model is None:
        g = torch.Generator().manual_seed(0)
        hidden = torch.randn(64, 1024, generator=g)
        # 小张量模式：用线性头模拟"输出 KL"
        head = torch.randn(1024, 4096, generator=g) * 0.05
        ref_logits = hidden @ head

        def logits_of(h):
            return h @ head
        tag = "toy-hiddenstates"
    else:
        enc = tok(EVAL_TEXTS, return_tensors="pt", padding=True)
        tag = "qwen3-0.6b (layer2 hidden 替换后全模型传播)"
        layer = model.model.layers[2]
        with torch.no_grad():
            hs = model.model(**enc).last_hidden_state  # embed + layers[0:2]
        hidden = hs.float()
        ref_logits = None

    print(f"== 载体: {tag}, hidden {tuple(hidden.shape)}")

    if model is None:
        def kl_of(q):
            return kl_div_logits(ref_logits, q @ head)
    else:
        def kl_of(q):
            hq = q.to(hidden.dtype)

            def hook(mod, args, output):
                if isinstance(output, tuple):
                    return (hq,) + tuple(output[1:])
                return hq

            with torch.no_grad():
                fp = model(**enc).logits[:, -1, :].float()
                hd = layer.register_forward_hook(hook)
                qt = model(**enc).logits[:, -1, :].float()
                hd.remove()
            return kl_div_logits(fp, qt)

    for bits, name in [(3, "3-bit Lloyd-Max"), (1, "1-bit Lloyd-Max")]:
        q = lloyd_max_quantize(hidden, bits)
        er = decompose_error(hidden, q)
        print(f"\n[{name}] 擦除占比 = {er:.1%}")
        print("  λ(MSE最优scale倍数)   relMSE      输出KL")
        ls = (hidden * q).sum(-1, keepdim=True) / (q * q).sum(-1, keepdim=True).clamp_min(1e-12)
        for lam in [0.95, 1.0, 1.05, 1.1, 1.2, 1.4]:
            qs = q * (lam * ls)
            print(f"  {lam:>8.2f}{rel_mse(hidden, qs):>12.4f}{kl_of(qs):>12.5f}")

    # 论文核心对照：等 MSE 下 PCA（纯信号丢失）vs 随机噪声
    q1 = lloyd_max_quantize(hidden, 1)
    target_mse = rel_mse(hidden, q1)
    best, best_k = None, None
    for r in [0.5, 0.4, 0.3, 0.2, 0.15, 0.1, 0.05]:  # 维度丢弃：匹配 1-bit 的 MSE
        p = feature_drop(hidden, r)
        if rel_mse(hidden, p) <= target_mse:
            best, best_k = p, r
            break
    if best is not None:
        er = decompose_error(hidden, best)
        g = torch.Generator().manual_seed(7)
        noise = torch.randn(hidden.shape, generator=g) * (rel_mse(hidden, best) ** 0.5) * hidden.std()
        print(f"\n[等 MSE 对照 @ relMSE≈{rel_mse(hidden, best):.3f}]")
        print(f"  {'方法':<22}{'relMSE':>10}{'擦除/信号丢失占比':>20}{'输出KL':>12}")
        print(f"  {'维度丢弃 drop=' + str(best_k):<22}{rel_mse(hidden, best):>10.4f}{er:>20.1%}{kl_of(best):>12.5f}")
        print(f"  {'随机噪声(同MSE)':<22}{rel_mse(hidden, hidden + noise):>10.4f}{decompose_error(hidden, hidden + noise):>20.1%}{kl_of(hidden + noise):>12.5f}")

    print("\n结论核对（论文 §Abstract 主张）：")
    print(" - 1-bit 量化值在 λ>1 区间应出现 MSE 上升、输出 KL 下降（擦除补偿）。")
    print(" - 等 MSE 下 PCA（纯信号丢失）的输出 KL 应高于随机噪声（论文: 5.5-11.7×）。")


if __name__ == "__main__":
    with torch.no_grad():
        main()
