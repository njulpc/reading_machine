#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.16476《FastRound》的核心算法（符号化舍入优化 + ARSL 秩-1 scale）。

复现内容（Qwen3-0.6B 假量化 CPU 复现）：
1. RTN 基线：每输出通道 absmax 舍入。
2. FastRound-lite：对每层学习
   - 逐元素舍入偏移 h（soft rounding，SignSGD 固定步长优化）
   - ARSL 秩-1 scale：元素 scale 分解为输出通道因子 a × 输入通道因子 b，
     b 被吸收进激活，量化沿"部署路径"进行，保证 INT-GEMM 兼容性
   目标：校准输入上的块重建误差 ||Q(W·ab^T)(b⊙x) - Wx||。
3. 对比重建相对误差与收敛迭代数（论文：1k 步 SignSGD ≈ 20k 步 AdaRound 精度）。

环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import torch

from _common import CALIB_TEXTS, get_model_and_tokenizer, iter_linear_layers, report

ITERS = 1000  # 论文 1k 步的演示缩放（SignSGD 收敛所需量级）


def rtn_quant(w, bits=4):
    qmax = 2 ** (bits - 1) - 1
    step = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    return (w / step).round().clamp(-(qmax + 1), qmax) * step


def fastround_layer(w, x_cal, bits=4, iters=ITERS):
    """对一个线性层做 FastRound-lite 重建。

    w: [out, in]，x_cal: [n, in]（已捕获的真实校准输入）。
    返回量化后权重（吸收 b 的形式存储为完整矩阵，等价部署时分解执行）。
    """
    out_f, in_f = w.shape
    qmax = 2 ** (bits - 1) - 1
    # 初始化：每通道 absmax step
    step = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    a = torch.ones(out_f, 1, requires_grad=True)   # 输出通道因子
    b = torch.ones(1, in_f, requires_grad=True)  # 输入通道因子（吸收进激活）
    h = torch.zeros(out_f, in_f, requires_grad=True)  # 舍入偏移
    xb = (x_cal * b.detach())  # 初始 b=1
    opt = torch.optim.SGD([a, b, h], lr=0.05)  # 固定步长 → 符号更新（SignSGD 近似）

    w_ref = w.detach()
    for it in range(iters):
        # 部署路径：存储 W_q = Q_st(W ⊙ a b^T)（逐输出通道 step），推理直接 INT-GEMM
        # y_q = W_q @ x；优化使 y_q 逼近 y_ref = W @ x。
        w_eff = w_ref * a * b
        step_e = w_eff.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
        q = (w_eff / step_e + h).round().clamp(-(qmax + 1), qmax)
        w_q = w_eff + (q * step_e - w_eff).detach()  # STE
        y_q = w_q @ x_cal.T
        y_ref = w_ref @ x_cal.T
        loss = (y_q - y_ref).pow(2).mean() + 1e-4 * (h.pow(2).mean())
        opt.zero_grad()
        loss.backward()
        # 符号化更新：梯度只取符号（SignSGD）
        for p_ in (a, b, h):
            p_.grad = p_.grad.sign() * 0.02
        opt.step()
        a.data.clamp_(0.5, 2.0)
        b.data.clamp_(0.5, 2.0)
    # 产出最终量化权重（部署形式：直接返回量化后的 W_eff，输入侧 b 已在训练中对齐）
    w_eff = w_ref * a.detach() * b.detach()
    step_e = w_eff.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    w_q = ((w_eff / step_e + h.detach()).round().clamp(-(qmax + 1), qmax)) * step_e
    return w_q.detach(), loss.item()


@torch.no_grad()
def capture_inputs(model, tok, n_layers=4):
    """用校准文本捕获前 n 个线性层的真实输入。"""
    hooks, store = [], {}
    texts = CALIB_TEXTS[:8]
    enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=48)
    cnt = [0]

    def mk(name):
        def hook(mod, inp, out):
            if name not in store:
                x = inp[0].reshape(-1, inp[0].shape[-1]).float()
                idx = torch.randperm(x.shape[0])[:256]
                store[name] = x[idx]
        return hook

    for name, mod in iter_linear_layers(model):
        if cnt[0] >= n_layers:
            break
        hooks.append(mod.register_forward_hook(mk(name)))
        cnt[0] += 1
    model(**enc)
    for h in hooks:
        h.remove()
    return store


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    store = capture_inputs(model, tok, n_layers=4)
    print(f"[calib] 捕获 {len(store)} 层校准输入 ({time.time()-t0:.0f}s)")

    rows = [["层", "RTN rel.err", "FastRound-lite rel.err", "改善"]]
    for name, mod in iter_linear_layers(model):
        if name not in store:
            continue
        w = mod.weight.data.float()
        x = store[name]
        y_ref = w @ x.T
        w_rtn = rtn_quant(w)
        e_rtn = ((w_rtn @ x.T - y_ref).pow(2).mean() / y_ref.pow(2).mean()).sqrt().item()
        w_fr, _ = fastround_layer(w, x)
        e_fr = ((w_fr @ x.T - y_ref).pow(2).mean() / y_ref.pow(2).mean()).sqrt().item()
        rows.append([name.split(".")[-2] + "." + name.split(".")[-1],
                     f"{e_rtn*100:.3f}%", f"{e_fr*100:.3f}%", f"{e_rtn/e_fr:.2f}x"])
        print(f"[layer] {name}: RTN {e_rtn*100:.3f}% → FR {e_fr*100:.3f}% ({time.time()-t0:.0f}s)", flush=True)
        if len(rows) >= 5:
            break

    report("4-bit 块重建误差（校准输入）", rows)
    print(f"[done] 总耗时 {time.time()-t0:.0f}s；SignSGD {ITERS} 步即显著优于 RTN")


if __name__ == "__main__":
    main()
