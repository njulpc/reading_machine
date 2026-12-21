#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OQER（arXiv 2612.20204）核心算法复现：输出加权低秩量化误差校正。

流程：
1) FP 模型上采集每个 Linear 的输入激活 X 与输出梯度 dL/dy（一次前向+反向）。
2) 计算 H = E[xxᵀ]（Cholesky 分解得 L），g2 = E[(dL/dy)^2]（对角 Fisher/梯度二阶矩）。
3) 3-bit RTN 量化得 W_q 与残差 R。
4) 加权低秩重建：
   - OQER:  min || G^{1/2}(R-D) L ||_F  ->  D = G^{-1/2} @ top-r SVD(G^{1/2} R L) @ L^{-1}
   - 激活加权对照: G=I
5) 困惑度评估对比。
"""
import os, sys, time, math
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, CALIB_TEXTS, EVAL_TEXTS,
                     eval_perplexity, report, quantize_tensor_rtn)

DEV = "cpu"
torch.manual_seed(0)
BITS = 3


def calibrate_stats(model, tok, texts, max_len=64):
    """一次前向+反向，采集每层 Linear 的 X 与 dL/dy。"""
    Xs, Gs = {}, {}
    hooks = []

    def mk_fwd(name, mod):
        def hook(module, args):
            x = args[0]
            Xs[name] = x.detach().reshape(-1, x.shape[-1]).float().cpu()
        return hook

    def mk_bwd(name, mod):
        def hook(module, gin, gout):
            g = gout[0]
            Gs[name] = g.detach().reshape(-1, g.shape[-1]).float().cpu()
        return hook

    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear):
            hooks.append(mod.register_forward_pre_hook(mk_fwd(name, mod)))
            hooks.append(mod.register_full_backward_hook(mk_bwd(name, mod)))

    enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
    model.requires_grad_(True)   # 校准需要反传，临时打开梯度
    out = model(**enc, labels=enc["input_ids"])
    out.loss.backward()
    model.requires_grad_(False)
    for h in hooks:
        h.remove()
    return Xs, Gs


def lowrank_correction(R, H, g2, rank, mode):
    """mode: 'oqer' 输出加权 或 'act' 激活加权(G=I)。
    用对称平方根 H^{1/2}=Q diag(max(eig,eps))^{1/2} Q^T，避免 Cholesky 在
    秩亏（校准样本数 < 维度）时的数值问题。"""
    H = 0.5 * (H + H.t())
    evals, evecs = torch.linalg.eigh(H)
    floor = 1e-6 * evals.max().clamp_min(1e-12)
    sevals = evals.clamp_min(floor)
    Hh = (evecs * sevals.sqrt()) @ evecs.t()            # H^{1/2}
    Hhinv = (evecs * sevals.sqrt().reciprocal()) @ evecs.t()  # H^{-1/2}
    if mode == "oqer":
        s = g2.clamp_min(1e-12).sqrt()                  # G^{1/2} 的对角
        s_inv = s.reciprocal()
        M = (s[:, None] * R) @ Hh                       # diag(s) @ R @ Hh，广播避免物化 [out,out]
    else:
        M = R @ Hh
    U, S, Vh = torch.linalg.svd(M, full_matrices=False)
    r = min(rank, S.shape[0])
    D = U[:, :r] * S[:r] @ Vh[:r]                       # M 的秩 r 截断
    if mode == "oqer":
        D = s_inv[:, None] * D                          # 左乘 G^{-1/2}（广播）
    D = D @ Hhinv                                       # 右乘 H^{-1/2}
    return D.contiguous()


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)

    ppl_fp = eval_perplexity(model, tok)
    print(f"[eval] FP32 ppl = {ppl_fp:.4f}", flush=True)

    # ---- 1) 校准统计 ----
    t0 = time.time()
    Xs, Gs = calibrate_stats(model, tok, CALIB_TEXTS)
    for _p in model.parameters():          # 释放校准反传的参数梯度（约 2.4GB），防内存压力杀进程
        _p.grad = None
    print(f"[calib] 捕获 {len(Xs)} 层统计, {time.time()-t0:.1f}s", flush=True)

    # ---- 2) 逐层量化 + 校正 ----
    layers = [(n, m) for n, m in model.named_modules() if isinstance(m, torch.nn.Linear)]
    pristine = {n: m.weight.data.clone() for n, m in layers}   # 原始权重，供各配置独立量化
    results = {}
    configs = [("rtn", None, 0), ("act_r64", "act", 64), ("oqer_r64", "oqer", 64), ("oqer_r32", "oqer", 32)]

    for tag, mode, rank in configs:
        t0 = time.time()
        rel = []
        for name, mod in layers:
            W = pristine[name]                 # 每个配置都从原始 FP 权重出发
            Wq, _ = quantize_tensor_rtn(W, BITS, group_size=128)
            if mode is None:
                mod.weight.data.copy_(Wq)
            else:
                X = Xs[name]
                H = (X.t() @ X) / X.shape[0]
                g2 = Gs[name].pow(2).mean(0) if mode == "oqer" else None
                R = W - Wq
                D = lowrank_correction(R, H, g2, rank, mode)
                rel.append((D.norm() / R.norm().clamp_min(1e-12)).item())
                mod.weight.data.copy_(Wq + D)
        ppl = eval_perplexity(model, tok)
        results[tag] = ppl
        diag = f"  ||D||/||R|| mean={sum(rel)/len(rel):.3f}" if rel else ""
        print(f"[{tag}] ppl = {ppl:.4f}{diag}  ({time.time()-t0:.1f}s)", flush=True)

    rows = [["配置", "额外存储(bit/weight)", "ppl"],
            ["FP32", "-", f"{ppl_fp:.4f}"],
            ["W3 RTN", "0", f"{results['rtn']:.4f}"],
            ["W3 + 激活加权低秩 r64", "64*(out+in)/(out*in)*16", f"{results['act_r64']:.4f}"],
            ["W3 + OQER r64", "同上", f"{results['oqer_r64']:.4f}"],
            ["W3 + OQER r32", "减半", f"{results['oqer_r32']:.4f}"]]
    report("OQER 复现结果（Qwen3-0.6B，3-bit）", rows)
    print("\n[done]", flush=True)


if __name__ == "__main__":
    main()
