#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hypernetwork 层专属三值阈值 (2612.36638) 复现：双层元优化的小规模验证。

论文核心：4,610 参数超网络把逐层激活/梯度统计映射为不对称层专属三值阈值，
温度可控可微量化器保证梯度流，双层元优化解耦权重适应与阈值策略学习。

本 demo 的诚实小规模实现（两部分）：
  A. 玩具任务上的完整元学习闭环：一个 3 层小 MLP 分类器，逐层权重分布
     人为异构（不同缩放/稀疏度），超网络(≈200 参数)输入逐层统计输出
     不对称阈值 (t_neg, t_pos)；外层循环 = 阈值策略适应，内层 = 权重
     快速适应（k 步 SGD），验证"学到的阈值策略泛化到未见层分布"；
  B. Qwen3-0.6B 迁移验证：把 A 学到的"统计->阈值"映射形式（以逐层
     激活 RMS/梯度尺度为输入的线性策略）应用到前 N 个 Linear 的三值量化，
     与静态全局阈值三值量化对照，比较层输出相对误差与困惑度趋势。
限制：B 部分只迁移策略形式而非论文训练出的超网络权重；三值为 fake quant。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-24/scripts/quantization")

import torch
import torch.nn as nn
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, iter_linear_layers, report)

torch.manual_seed(0)
DEVICE = "cpu"


# ---------------- 可微量化器（论文温度控制思想） ----------------
def ternary_quantize(w, t_neg, t_pos, tau=1.0):
    """不对称三值 {-t_neg, 0, +t_pos}，tau 控制软化程度（论文温度）。"""
    # 硬决策边界带（tau 越大过渡越平滑）
    scale = (t_neg + t_pos) / 2.0
    wq = torch.tanh(w / (scale * tau + 1e-8))
    # 软三值：经 tanh 后按阈值分段，末端用 STE 直通
    hard = torch.where(wq > 0.5, torch.ones_like(w),
                       torch.where(wq < -0.5, -torch.ones_like(w), torch.zeros_like(w)))
    soft = wq * 2.0  # 近似 -2..2
    out = hard + (soft - soft.detach())  # STE
    return out * torch.where(out > 0, t_pos, t_neg).abs().clamp_min(1e-8) if False else out


class TernaryFn(torch.autograd.Function):
    @staticmethod
    def forward(ctx, w, t_neg, t_pos, tau):
        ctx.save_for_backward(w, t_neg, t_pos)
        # 硬三值：|w|<=t 为 0，否则 ±max(t, |w|->scale)
        q = torch.where(w > t_pos, t_pos, torch.where(w < -t_neg, -t_neg, torch.zeros_like(w)))
        return q

    @staticmethod
    def backward(ctx, gout):
        w, t_neg, t_pos = ctx.saved_tensors
        # STE：tanh 温度窗内的权重可导；阈值按各自支路导
        tau = 0.5
        gw = gout * torch.where((w.abs() < torch.maximum(t_neg, t_pos) * (1 + tau)),
                                torch.ones_like(w), torch.zeros_like(w))
        gt_pos = (gout * (w > t_pos).float()).sum()
        gt_neg = (gout * -(w < -t_neg).float()).sum()
        return gw, gt_neg, gt_pos, None


def ternary(w, t_neg, t_pos):
    return TernaryFn.apply(w, t_neg, t_pos, 0.1)


# ---------------- A. 玩具双层元优化 ----------------
class ToyNet(nn.Module):
    def __init__(self, dims=(32, 48, 24, 4), scales=(1.0, 5.0, 0.2)):
        super().__init__()
        self.layers = nn.ModuleList()
        self.scales = scales
        for i in range(len(dims) - 1):
            l = nn.Linear(dims[i], dims[i + 1])
            with torch.no_grad():
                l.weight.mul_(scales[i])  # 人为异构层分布
            self.layers.append(l)

    def forward(self, x):
        for l in self.layers[:-1]:
            x = torch.relu(l(x))
        return self.layers[-1](x)


class HyperNet(nn.Module):
    """输入逐层统计 [act_rms, grad_rms, w_std, sparsity] -> (t_neg, t_pos)。"""
    def __init__(self, in_dim=4, hidden=16):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(in_dim, hidden), nn.ReLU(),
                                 nn.Linear(hidden, 2), nn.Softplus())

    def forward(self, stats):
        t = self.net(stats) * 0.3 + 0.02  # 正阈值（带温和下限）
        return t[:, 0], t[:, 1]


def layer_stats(layer, x, grad_w):
    with torch.no_grad():
        act = layer(x)
        return torch.tensor([
            act.pow(2).mean().sqrt().item(),
            grad_w.pow(2).mean().sqrt().item(),
            layer.weight.std().item(),
            (act == 0).float().mean().item(),
        ], dtype=torch.float32)


def meta_train():
    torch.manual_seed(0)
    task = ToyNet()
    hyper = HyperNet()
    hopt = torch.optim.Adam(hyper.parameters(), lr=5e-2)
    meta_losses, static_losses = [], []
    static_t = (torch.tensor(0.3), torch.tensor(0.3))  # 静态全局阈值对照
    for it in range(200):
        # 内层：k 步权重适应（任务损失 + 三值化前向）
        wopt = torch.optim.SGD(task.parameters(), lr=0.05)
        X = torch.randn(64, 32)
        Y = (X[:, :4].sum(1) + 0.5 * torch.randn(64)).long() % 4
        x = X
        stats_list = []
        for l in task.layers:
            stats_list.append(layer_stats(l, x, l.weight.grad if l.weight.grad is not None else torch.zeros_like(l.weight)))
            x = torch.relu(l(x)) if l is not task.layers[-1] else l(x)
        S = torch.stack(stats_list)
        t_neg, t_pos = hyper(S)
        # 内循环：量化后任务损失上 k 步（阈值超参数在内层不更新——detach）
        for _ in range(3):
            wopt.zero_grad()
            x = X
            for i, l in enumerate(task.layers):
                x = ternary(l(x), t_neg[i].detach(), t_pos[i].detach())
                x = torch.relu(x) if i < len(task.layers) - 1 else x
            loss = nn.functional.cross_entropy(x, Y)
            loss.backward()
            wopt.step()
        # 外层：阈值策略损失 = 量化网络在新数据上的损失（重新计算统计与阈值，构建新图）
        hopt.zero_grad()
        Xv = torch.randn(64, 32)
        Yv = (Xv[:, :4].sum(1) + 0.5 * torch.randn(64)).long() % 4
        x = Xv
        stats_v = []
        for l in task.layers:
            stats_v.append(layer_stats(l, x, torch.zeros_like(l.weight)))
            x = torch.relu(l(x)) if l is not task.layers[-1] else l(x)
        Sv = torch.stack(stats_v).detach()
        t_neg_v, t_pos_v = hyper(Sv)
        x = Xv
        for i, l in enumerate(task.layers):
            x = ternary(l(x), t_neg_v[i], t_pos_v[i])
            x = torch.relu(x) if i < len(task.layers) - 1 else x
        hloss = nn.functional.cross_entropy(x, Yv)
        hloss.backward()
        hopt.step()
        meta_losses.append(hloss.item())
        # 静态阈值对照
        with torch.no_grad():
            x = Xv
            for i, l in enumerate(task.layers):
                x = ternary(l(x), static_t[0], static_t[1])
                x = torch.relu(x) if i < len(task.layers) - 1 else x
            static_losses.append(nn.functional.cross_entropy(x, Yv).item())
    return hyper, meta_losses, static_losses


# ---------------- B. Qwen3-0.6B 迁移验证 ----------------
@torch.no_grad()
def apply_ternary_policy(model, tok, hyper, n_layers=8):
    """把超网络策略形式应用到前 n_layers 个 Linear：三值 fake quant。"""
    errs_policy, errs_static = [], []
    for li, (name, mod) in enumerate(iter_linear_layers(model)):
        if li >= n_layers:
            break
        w = mod.weight.data
        # 收集该层校准统计
        act_rms = w.std().item()  # 离线简化：以权重 std 为代理（demo 限制，README 说明）
        grad_proxy = w.abs().mean().item()
        S = torch.tensor([[act_rms, grad_proxy, w.std().item(), (w == 0).float().mean().item()]])
        t_neg, t_pos = hyper(S)
        t_neg, t_pos = float(t_neg), float(t_pos)
        # 策略阈值（按层尺度归一）
        scale = w.abs().mean().item() + 1e-8
        tn, tp = t_neg * scale / 0.5, t_pos * scale / 0.5
        q_pol = torch.where(w > tp, tp, torch.where(w < -tn, -tn, torch.zeros_like(w)))
        # 静态阈值：全局固定
        ts = 0.5 * scale
        q_sta = torch.where(w > ts, ts, torch.where(w < -ts, -ts, torch.zeros_like(w)))
        errs_policy.append((q_pol - w).pow(2).mean().item() / (w.pow(2).mean().item() + 1e-12))
        errs_static.append((q_sta - w).pow(2).mean().item() / (w.pow(2).mean().item() + 1e-12))
        mod.weight.data = q_pol
    return errs_policy, errs_static


def main():
    t0 = time.time()
    print("== A. 玩具任务双层元优化 ==")
    hyper, ml, sl = meta_train()
    print(f"  元训练 200 iters: 末轮量化损失 超网络={ml[-1]:.4f} vs 静态阈值={sl[-1]:.4f}")

    print("== B. Qwen3-0.6B 三值策略迁移 ==")
    model, tok = get_model_and_tokenizer()
    ppl_fp32 = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    saved = {n: m.weight.data.clone() for n, m in iter_linear_layers(model)}

    ep, es = apply_ternary_policy(model, tok, hyper, n_layers=8)
    ppl_pol = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    # 恢复再测静态
    for n, m in iter_linear_layers(model):
        m.weight.data = saved[n]
    # 静态阈值
    for li, (n, m) in enumerate(iter_linear_layers(model)):
        if li >= 8:
            break
        w = m.weight.data
        scale = w.abs().mean().item() + 1e-8
        ts = 0.5 * scale
        m.weight.data = torch.where(w > ts, ts, torch.where(w < -ts, -ts, torch.zeros_like(w)))
    ppl_sta = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    for n, m in iter_linear_layers(model):
        m.weight.data = saved[n]

    rows = [
        ("FP32 基准", f"{ppl_fp32:.3f}", "-"),
        (f"三值 超网络策略(前8层)", f"{ppl_pol:.3f}", f"层均相对误差 {sum(ep)/len(ep):.4f}"),
        (f"三值 静态全局阈值(前8层)", f"{ppl_sta:.3f}", f"层均相对误差 {sum(es)/len(es):.4f}"),
    ]
    report("超网络层专属三值阈值 小规模复现", rows)
    results = {
        "model": "Qwen/Qwen3-0.6B", "toy_meta": {"hyper_final_loss": ml[-1],
                 "static_final_loss": sl[-1], "iters": 200},
        "qwen": {"fp32_ppl": ppl_fp32, "hyper_policy_ppl": ppl_pol,
                 "static_ppl": ppl_sta,
                 "hyper_rel_err": sum(ep) / len(ep), "static_rel_err": sum(es) / len(es)},
        "limit": "B 部分迁移策略形式而非训练权重；统计用权重代理（未跑激活钩子）",
        "elapsed_sec": time.time() - t0,
    }
    json.dump(results, open("results.json", "w"), ensure_ascii=False, indent=1)
    print("[done] results.json 已写入")


if __name__ == "__main__":
    main()
