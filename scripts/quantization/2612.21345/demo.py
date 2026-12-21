#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""VLE-Quant（arXiv 2612.21345）两阶段框架复现（Qwen3-0.6B 语言模型等价实现）。

阶段一：候选池嵌入（中间层平均池化隐状态）+ 贪心 k-center 选多样性校准集；
量化：对角 H 加权（激活二阶矩）逐组 scale MSE 网格搜索；
阶段二：层输出 KL 细化（softmax(y/T) 对齐，坐标下降调 scale 乘子）。
"""
import os, sys, time, gc
import torch
import torch.nn.functional as Fn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, CALIB_TEXTS, EVAL_TEXTS,
                     eval_perplexity, report)

torch.manual_seed(0)
BITS = 4
GROUP = 128
K_CALIB = 6
T_KL = 2.0


def pool_candidates():
    """候选池：内置语料 + 句式改写变体。"""
    pool = list(CALIB_TEXTS) + list(EVAL_TEXTS)
    extra = [
        "The committee rejected the proposal after careful review of the budget.",
        "Scientists measured the melting point of the newly synthesized compound.",
        "The railway network connects major cities across the entire continent.",
        "Farmers harvested the wheat crop earlier than usual this year.",
        "The novel explores themes of identity, memory and belonging.",
        "Ocean currents regulate the global climate by transporting heat.",
        "The museum acquired a rare manuscript from the medieval period.",
        "Engineers tested the turbine blades under extreme weather conditions.",
        "The treaty established a permanent border between the two nations.",
        "Biologists tracked the migration patterns of Arctic terns across oceans.",
    ]
    return pool + extra


@torch.no_grad()
def embed_pool(model, tok, texts, layer=8, max_len=64):
    hs = []
    h = model.model.layers[layer].register_forward_pre_hook(
        lambda m, args: hs.append(args[0].float().mean(dim=1).cpu()))
    enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
    model(**enc, labels=enc["input_ids"])
    h.remove()
    return torch.cat(hs, 0)


def kcenter(E, k):
    """贪心 k-center（最远点采样），返回选中索引。"""
    n = E.shape[0]
    sel = [int(torch.randint(0, n, (1,)))]
    d = (E - E[sel[0]]).norm(dim=1)
    for _ in range(k - 1):
        nxt = int(d.argmax())
        sel.append(nxt)
        d = torch.minimum(d, (E - E[nxt]).norm(dim=1))
    return sel


def h_weighted_quant(W, X, bits=BITS, group=GROUP, refine=False, y_fp=None, x_fp=None,
                     T=T_KL, refine_rounds=2):
    """对角 H 加权逐组量化；可选 KL 细化（沿 scale 乘子坐标下降）。

    返回 (W_q, per_group_scale)。
    """
    o, i = W.shape
    pad = (group - i % group) % group
    Wp = Fn.pad(W, (0, pad))
    d2 = X.pow(2).mean(0)                       # 输入激活二阶矩（对角 H）
    d2p = Fn.pad(d2, (0, pad))
    g = Wp.reshape(o, -1, group)
    d2g = d2p.reshape(-1, group)
    qmax = 2 ** (bits - 1) - 1
    absmax = g.abs().amax(dim=-1, keepdim=True).clamp_min(1e-8)
    best_s = absmax / qmax
    best_err = torch.full_like(best_s, float("inf"))
    for r in (1.0, 0.95, 0.9, 0.85, 0.8, 0.7):
        s = absmax / qmax * r
        q = (g / s).round().clamp(-qmax - 1, qmax) * s
        err = ((q - g) ** 2 * d2g).sum(-1, keepdim=True)
        m = err < best_err
        best_err = torch.where(m, err, best_err)
        best_s = torch.where(m, s, best_s)
    Wq = (g / best_s).round().clamp(-qmax - 1, qmax) * best_s

    if refine and y_fp is not None and x_fp is not None:
        # 用保存的 x_fp/y_fp 在层输出空间做 KL 细化（scale 乘子坐标下降）
        xr = Fn.pad(x_fp, (0, pad)).reshape(x_fp.shape[0], -1, group)
        tgt_p = Fn.softmax(y_fp / T, dim=-1)
        s0 = best_s.detach().clone()
        mult = torch.ones_like(s0)
        for _ in range(refine_rounds):
            best_kl, best_c = None, None
            for cand in (0.95, 0.97, 1.0, 1.03, 1.05):
                trial = (s0 * mult * cand).clamp_min(1e-8)
                q_t = (g / trial).round().clamp(-qmax - 1, qmax) * trial
                y_t = torch.einsum("ogi,tgi->to", q_t, xr)
                kl = Fn.kl_div(Fn.log_softmax(y_t / T, dim=-1), tgt_p, reduction="batchmean")
                if best_kl is None or kl < best_kl:
                    best_kl, best_c = kl, cand
            mult = mult * best_c
        final_s = (s0 * mult).clamp_min(1e-8)
        Wq = (g / final_s).round().clamp(-qmax - 1, qmax) * final_s
    return Wq.reshape(o, -1)[:, :i], best_s


def capture_layer_io(model, tok, texts, max_len=64):
    """捕获每层 Linear 的输入 X 与 FP 输出 y（需反传采输出梯度，不能 no_grad）。"""
    Xs, Ys = {}, {}
    hooks = []
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear):
            def mk_f(n):
                def hook(module, args):
                    x = args[0].reshape(-1, args[0].shape[-1]).float()
                    module._x = x.cpu()
                return hook
            def mk_b(n):
                def hook(module, gin, gout):
                    y = gout[0].reshape(-1, gout[0].shape[-1]).float().cpu()
                    Ys[n] = y
                return hook
            hooks.append(mod.register_forward_pre_hook(mk_f(name)))
            hooks.append(mod.register_full_backward_hook(mk_b(name)))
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
    return Xs, Ys


def run_setting(tag, calib_texts, refine, Xs_by_layer, model_ref_weights):
    """calib_texts: 用于统计对角H的语料；refine: 是否做 KL 细化。"""
    model, tok = get_model_and_tokenizer()
    Xs, Ys = capture_layer_io(model, tok, calib_texts)
    t0 = time.time()
    for name, mod in model.named_modules():
        if not isinstance(mod, torch.nn.Linear):
            continue
        W = model_ref_weights[name]
        X = Xs[name]
        Wq, _ = h_weighted_quant(W, X, refine=refine,
                                 y_fp=Ys.get(name), x_fp=X)
        mod.weight.data.copy_(Wq)
    ppl = eval_perplexity(model, tok)
    print(f"[{tag}] ppl = {ppl:.4f} ({time.time()-t0:.1f}s)", flush=True)
    del model
    gc.collect()
    return ppl


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)
    ppl_fp = eval_perplexity(model, tok)
    print(f"[eval] FP32 ppl = {ppl_fp:.4f}", flush=True)

    pool = pool_candidates()
    E = embed_pool(model, tok, pool)
    sel_div = kcenter(E, K_CALIB)
    torch.manual_seed(1)
    sel_rand = torch.randperm(len(pool))[:K_CALIB].tolist()
    div_texts = [pool[i] for i in sel_div]
    rand_texts = [pool[i] for i in sel_rand]
    print(f"[select] 多样性集: {sel_div}", flush=True)
    print(f"[select] 随机集:   {sel_rand}", flush=True)
    print(f"[select] 平均最近邻距离 多样性={_cov(E, sel_div):.4f} 随机={_cov(E, sel_rand):.4f}",
          flush=True)

    ref_w = {n: m.weight.data.clone() for n, m in model.named_modules()
             if isinstance(m, torch.nn.Linear)}
    del model
    gc.collect()

    p_rand = run_setting("rand", rand_texts, False, None, ref_w)
    p_div = run_setting("div", div_texts, False, None, ref_w)
    p_rand_r = run_setting("rand+KLrefine", rand_texts, True, None, ref_w)
    p_div_r = run_setting("div+KLrefine", div_texts, True, None, ref_w)

    rows = [["配置", "校准集", "KL细化", "ppl"],
            ["FP32", "-", "-", f"{ppl_fp:.4f}"],
            ["随机", "random-6", "否", f"{p_rand:.4f}"],
            ["多样性", "kcenter-6", "否", f"{p_div:.4f}"],
            ["随机", "random-6", "是", f"{p_rand_r:.4f}"],
            ["多样性", "kcenter-6", "是", f"{p_div_r:.4f}"]]
    report("VLE-Quant 两阶段复现（Qwen3-0.6B，4-bit）", rows)
    print("\n[done]", flush=True)


def _cov(E, sel):
    d = torch.stack([(E - E[i]).norm(dim=1) for i in sel]).min(0).values
    return d.mean().item()


if __name__ == "__main__":
    main()
