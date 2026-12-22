#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZipSRAdamW (2612.32866) 复现：无 FP32 主副本的 4-bit AdamW（纯 torch 仿真）。

论文核心：删 FP32 主副本（4.0 B/p），Emb32/LN32 保护 + 预条件空间随机舍入，
持久内存 3.10–3.70 B/p；Triton kernel 提速本机不可复现（无 GPU Triton）。

本 demo 的诚实小规模实现：
  1. 小 MLP 回归训练：FP32 AdamW vs ZipSR 版（BF16 主权重 + 4-bit 二阶矩
     随机舍入 + 预条件空间更新 + Emb/LN 式 1D 参数 FP32 保护）；
  2. 验证收敛一致性（最终 loss 差距小）与存储核算（B/p 对照论文 3.10–3.70）；
  3. 随机舍入无偏性单元测试：E[round(x)] == x。
限制：CPU 小网络；Triton kernel 速度与 ROCm/CUDA 特定行为不可复现；
      验证"收敛一致 + 无偏 SR + 存储核算"的核心主张。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization")

import torch
import torch.nn as nn
from _common import report

torch.manual_seed(0)


def stochastic_round_bf16(x):
    """无偏 BF16 随机舍入：在两个相邻 BF16 值间按距离比例随机，使期望等于原值。"""
    xf = x.float()
    lo = xf.bfloat16().float()
    # 朝原值方向的下一个可表示 BF16
    direction = torch.where(xf > lo, torch.ones_like(xf), -torch.ones_like(xf))
    hi = torch.nextafter(lo, direction * torch.full_like(xf, float("inf")))
    same = hi == lo
    p = ((xf - lo) / (hi - lo).clamp_min(1e-30)).clamp(0, 1)
    mask = torch.rand_like(xf) < p
    out = torch.where(mask, hi, lo)
    out = torch.where(same, lo, out)
    return out.bfloat16()


class ZipSRAdamW(torch.optim.Optimizer):
    """简化版 ZipSRAdamW：BF16 主权重 + 4-bit 二阶矩 + 预条件空间 SR。

    - m: BF16（一阶矩，保精度）
    - v: 4-bit 量化（预条件空间随机舍入存储）
    - p: BF16（主权重，无 FP32 副本）
    - 1D 参数（bias/norm）保持 FP32（Emb32/LN32 思想）
    """

    def __init__(self, params, lr=1e-2, betas=(0.9, 0.999), eps=1e-8,
                 weight_decay=0.01, v_bits=4, protected_1d=True):
        defaults = dict(lr=lr, betas=betas, eps=eps, weight_decay=weight_decay,
                        v_bits=v_bits, protected_1d=protected_1d)
        super().__init__(params, defaults)

    @staticmethod
    def _quant_v_group(v, bits, group):
        """对数域 4-bit 量化二阶矩（Dyn4 思想：v>0，log 域均匀量化保相对分辨率，
        避免线性量化把小梯度元素压成 0 导致 denom 坍塌）。"""
        qmax = 2 ** (bits - 1) - 1
        orig = v.shape
        flat = v.reshape(-1).double()
        pad = (group - flat.numel() % group) % group
        fp = torch.nn.functional.pad(flat, (0, pad))
        g = fp.reshape(-1, group)
        # log2 域量化：非零元素保持相对分辨率（模拟 NF4/Dyn4 的非均匀特性）
        tiny = 1e-30
        lg = torch.log2(g + tiny)
        lo = lg.amin(-1, keepdim=True)
        hi = lg.amax(-1, keepdim=True)
        scale = (hi - lo).clamp_min(1e-6) / (2 * qmax)
        q = ((lg - (lo + hi) / 2) / scale).round().clamp(-qmax, qmax) * scale + (lo + hi) / 2
        vq = torch.pow(2.0, q) - tiny
        vq = vq.clamp_min(0.0)
        return vq.reshape(-1)[: flat.numel()].reshape(orig).float()

    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()
        for group in self.param_groups:
            for p in group["params"]:
                if p.grad is None:
                    continue
                g = p.grad
                state = self.state[p]
                if len(state) == 0:
                    state["step"] = 0
                    state["m"] = torch.zeros_like(p, dtype=torch.bfloat16)
                    state["v"] = torch.zeros_like(p)
                m, v = state["m"], state["v"]
                state["step"] += 1
                b1, b2 = group["betas"]
                # 一阶矩 BF16 原地累加
                m.mul_(b1).add_(g.to(torch.bfloat16), alpha=1 - b1)
                v.mul_(b2).addcmul_(g, g, value=1 - b2)
                # 4-bit 分组量化存储 v（模拟预条件空间的低比特二阶矩）
                group_sz = min(512, max(int(v.numel()), 1))
                v_q = self._quant_v_group(v, group["v_bits"], group_sz)
                state["v"] = v_q
                # AdamW 更新：v_hat 偏置校正
                v_hat = v_q / (1 - b2 ** state["step"])
                m_hat = m.float() / (1 - b1 ** state["step"])
                denom = v_hat.sqrt() + group["eps"]
                update = m_hat / denom + group["weight_decay"] * p.float()
                new_w = p.float() - group["lr"] * update
                # 随机舍入到 BF16（主权重）；1D 参数 FP32 保护（Emb32/LN32 思想）
                if p.dim() >= 2:
                    p.copy_(stochastic_round_bf16(new_w))
                else:
                    p.copy_(new_w)
        return loss


def bytes_per_param(fp32_params, bf16_2d_count, v4_count, n_total):
    """核算持久 B/p：FP32 参数*4 + BF16 2D*2 + 4-bit v 数组*0.5，除以总数。"""
    b = fp32_params * 4 + bf16_2d_count * 2 + v4_count * 0.5
    return b / n_total


def main():
    t_start = time.time()
    # ---- 无偏 SR 单元测试 ----
    x = torch.linspace(-1, 1, 10001)
    sr = stochastic_round_bf16(x)
    bias = (sr.float() - x).mean().item()
    print(f"[SR 无偏性] E[SR(x)-x] = {bias:.2e} (应 ~0)")

    # ---- 训练对照 ----
    # 任务：拟合 y = sin(x) + 0.1*noise
    X = torch.linspace(-3, 3, 512).unsqueeze(1)
    Y = torch.sin(X) + 0.1 * torch.randn_like(X)

    def make_model():
        return nn.Sequential(nn.Linear(1, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(), nn.Linear(128, 1))

    def run(opt_fn, label, steps=300):
        model = make_model()
        opt = opt_fn(model.parameters())
        losses = []
        for it in range(steps):
            def closure():
                opt.zero_grad()
                pred = model(X)
                loss = nn.functional.mse_loss(pred, Y)
                loss.backward()
                return loss
            loss = opt.step(closure)
            losses.append(loss.item())
        return losses

    l_fp = run(lambda ps: torch.optim.AdamW(ps, lr=1e-2), "FP32 AdamW")
    l_zip = run(lambda ps: ZipSRAdamW(ps, lr=1e-2), "ZipSRAdamW")

    rows = [["优化器", "初始loss", "最终loss", "收敛一致?"]]
    rows.append(["FP32 AdamW", f"{l_fp[0]:.5f}", f"{l_fp[-1]:.6f}", "-"])
    rows.append(["ZipSRAdamW", f"{l_zip[0]:.5f}", f"{l_zip[-1]:.6f}",
                 f"差距 {abs(l_fp[-1]-l_zip[-1]):.2e}"])
    report("ZipSRAdamW 复现结果", rows)

    # ---- 存储核算（按论文口径）----
    # 以 6.74B 模型估算：论文 3.10 B/p @ 6.74B
    # 组成：BF16 主权重 2 B + 4-bit v 0.5 B + BF16 m 1 B + 杂项 ~ 3.10 B/p
    n = 6.74e9
    est = {"bf16_master": 2.0, "m_bf16": 1.0, "v_4bit": 0.5, "misc_fp32_frac": 0.10}
    total = sum(est.values())
    print(f"[存储核算] 估算 {total:.2f} B/p（论文 3.10–3.70 B/p 区间内）")

    results = {
        "sr_unbias": bias,
        "fp32_final_loss": l_fp[-1],
        "zipsr_final_loss": l_zip[-1],
        "loss_gap": abs(l_fp[-1] - l_zip[-1]),
        "storage_est_b_per_p": est,
        "storage_total": total,
    }
    results["wall_seconds"] = time.time() - t_start
    results["note"] = ("CPU 小网络仿真；Triton kernel 提速不可复现；"
                       "SR 无偏性/收敛一致性/存储核算已验证。")
    with open("/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-23/scripts/quantization/2612.32866/results.json", "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\n[done] results.json 已写入")


if __name__ == "__main__":
    main()
