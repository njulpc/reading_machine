#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FH-MFQ（arXiv 2612.20546）核心算法复现：Fisher 加权 Hessian 通道级混合格式选择。

对 4-bit 权重量化，逐输出通道在 INT4（均匀）与 FP4(E2M1)（非均匀）之间选择：
  d(c, f) = F_c * Dw_c H Dw_c^T
其中 F_c = E[(dL/dy_c)^2]（输出侧 Fisher），H = E[xx^T]（输入激活二阶矩），
Dw_c = w_c - Q_f(w_c)。选 argmin_f d(c,f)。
"""
import os, sys, time, gc
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, CALIB_TEXTS, eval_perplexity,
                     report, fp4_grid_quantize_tensor)

torch.manual_seed(0)
BITS = 4


def int4_row_quant(w):
    qmax = 2 ** (BITS - 1) - 1
    s = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / qmax
    return (w / s).round().clamp(-qmax - 1, qmax) * s


def fp4_row_quant(w):
    s = w.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / 6.0
    return fp4_grid_quantize_tensor(w / s) * s


def weighted_err(Dw, H, F):
    M = Dw @ H
    energy = (M * Dw).sum(dim=1)
    return (F * energy).sum().item()


def calib_stats(model, tok, texts, max_len=64):
    Xs, Fs = {}, {}
    hooks = []
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear):
            def mk_fwd():
                def hook(module, args):
                    x = args[0].reshape(-1, args[0].shape[-1]).float()
                    module._x = x.cpu()
                return hook
            def mk_bwd(n):
                def hook(module, gin, gout):
                    g = gout[0].reshape(-1, gout[0].shape[-1]).float()
                    Fs[n] = g.pow(2).mean(0).cpu()
                return hook
            hooks.append(mod.register_forward_pre_hook(mk_fwd()))
            hooks.append(mod.register_full_backward_hook(mk_bwd(name)))
    enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
    model.requires_grad_(True)   # 校准需要反传，临时打开梯度
    out = model(**enc, labels=enc["input_ids"])
    out.loss.backward()
    model.requires_grad_(False)
    for h in hooks:
        h.remove()
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear):
            Xs[name] = mod._x
            del mod._x
    return Xs, Fs


def apply_format(model, Xs, Fs, fmt):
    """fmt: 'int4' | 'fp4' | 'mix'。返回统计。"""
    info = {"d": 0.0, "n_int4": 0, "n_fp4": 0}
    for name, mod in model.named_modules():
        if not isinstance(mod, torch.nn.Linear):
            continue
        W = mod.weight.data
        X, F = Xs[name], Fs[name].clamp_min(1e-12)
        H = (X.t() @ X) / X.shape[0]
        W_i, W_f = int4_row_quant(W), fp4_row_quant(W)
        if fmt == "int4":
            W_q = W_i
        elif fmt == "fp4":
            W_q = W_f
        else:
            e_i = ((W - W_i) @ H * (W - W_i)).sum(1)
            e_f = ((W - W_f) @ H * (W - W_f)).sum(1)
            pick = (F * e_f) < (F * e_i)
            W_q = torch.where(pick.unsqueeze(1), W_f, W_i)
            info["n_fp4"] += int(pick.sum()); info["n_int4"] += int((~pick).sum())
        info["d"] += weighted_err(W - W_q, H, F)
        mod.weight.data.copy_(W_q)
    return info


def run_pass(fmt, Xs, Fs):
    model, tok = get_model_and_tokenizer()
    t0 = time.time()
    info = apply_format(model, Xs, Fs, fmt)
    ppl = eval_perplexity(model, tok)
    print(f"[{fmt}] 加权失真={info['d']:.4f} ppl={ppl:.4f} ({time.time()-t0:.1f}s)"
          + (f" int4通道={info['n_int4']} fp4通道={info['n_fp4']}" if fmt == "mix" else ""), flush=True)
    del model
    gc.collect()
    return info, ppl


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)
    ppl_fp = eval_perplexity(model, tok)
    print(f"[eval] FP32 ppl = {ppl_fp:.4f}", flush=True)

    t0 = time.time()
    Xs, Fs = calib_stats(model, tok, CALIB_TEXTS)
    print(f"[calib] {len(Xs)} 层, {time.time()-t0:.1f}s", flush=True)
    del model
    gc.collect()

    info_i, ppl_i = run_pass("int4", Xs, Fs)
    info_f, ppl_f = run_pass("fp4", Xs, Fs)
    info_m, ppl_m = run_pass("mix", Xs, Fs)

    rows = [["配置", "校准加权失真", "ppl", "通道选择"],
            ["FP32", "-", f"{ppl_fp:.4f}", "-"],
            ["W4 INT4(逐行对称)", f"{info_i['d']:.3f}", f"{ppl_i:.4f}", "全部 INT4"],
            ["W4 FP4(E2M1 逐行)", f"{info_f['d']:.3f}", f"{ppl_f:.4f}", "全部 FP4"],
            ["W4 FH-MFQ 混合", f"{info_m['d']:.3f}", f"{ppl_m:.4f}",
             f"INT4 {info_m['n_int4']} / FP4 {info_m['n_fp4']}"]]
    report("FH-MFQ 复现（Qwen3-0.6B，4-bit）", rows)
    print("\n[done]", flush=True)


if __name__ == "__main__":
    main()
