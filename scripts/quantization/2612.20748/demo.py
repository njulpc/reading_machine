#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DBQ（arXiv 2612.20748）核心算法复现：GPTQ 误差补偿环内的 CSD 数字预算量化。

要点：
- CSD(canonical signed digit)：值表示为 sum d_i * 2^{p_i}, d_i in {-1,0,+1}，
  数字个数 = 非零 d_i 个数（硬连线乘法器成本代理）。
- GPTQ 逐列量化：用 H^{-1}（激活二阶矩的逆）做误差补偿；阻尼 Cholesky 实现。
- DBQ 取整目标：argmin_c (w_j + err_j - c)^2 + lam * digits(c)，
  候选 c 取 int4 网格最近点及 ±1/±2 邻点 ∪ 邻近 CSD 低数字值。
"""
import os, sys, time
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import get_model_and_tokenizer, CALIB_TEXTS, eval_perplexity, report

torch.manual_seed(0)
BITS = 4
QMAX = 2 ** (BITS - 1) - 1
QMIN = -(2 ** (BITS - 1))


# ---------------- CSD ----------------
def csd_digits(v, max_pos=7):
    """贪婪 CSD 编码：返回 (数字列表[(digit,pos)], 个数)。覆盖 int4 范围 [-8,7]。"""
    n = int(round(v))
    if n == 0:
        return [], 0
    sign = 1 if n > 0 else -1
    n = abs(n)
    digs = []
    while n:
        if n & 1:
            if n & 2 and n != 3:
                digs.append((-sign, 0))
                n += 1
            else:
                digs.append((sign, 0))
        n >>= 1
        digs = [(d, p + 1) for d, p in digs]
    return [d for d, p in digs], len(digs)


def digit_count_scalar(v):
    return csd_digits(v)[1]


# int4 值域 [-8,7] 的 CSD 数字查找表（向量化计数用）
_DIG_LUT = torch.tensor([digit_count_scalar(v) for v in range(QMIN, QMAX + 1)],
                        dtype=torch.float32)


def digit_sum(q):
    """q 为量化整数矩阵（值域 [QMIN,QMAX]），返回总 CSD 数字数（int）。"""
    return int(_DIG_LUT[(q.long() - QMIN)].sum().item())


def quant_row_rtn_ref(W):
    """per-channel int4 RTN 参照（论文等成本对照）。"""
    s = W.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / QMAX
    q = (W / s).round().clamp(QMIN, QMAX) * s
    return q, s


# ---------------- 校准 ----------------
@torch.no_grad()
def capture_inputs(model, tok, texts, max_len=64):
    Xs = {}
    hooks = []
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear):
            def mk():
                def hook(module, args):
                    x = args[0].reshape(-1, args[0].shape[-1]).float()
                    module._x = x.cpu()
                return hook
            hooks.append(mod.register_forward_pre_hook(mk()))
    enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
    model(**enc, labels=enc["input_ids"])
    for h in hooks:
        h.remove()
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear):
            Xs[name] = mod._x
            del mod._x
    return Xs


# ---------------- DBQ-GPTQ ----------------
def dbq_quant_layer(W, X, lam, group_size=128):
    """对 [out,in] 权重做 DBQ-GPTQ：组内 absmax scale 生成 int4 候选，
    在权重单位上做 GPTQ 逐列误差补偿；取整目标
        argmin_c (w_j + err_j - c)^2 + lam * digits(c)
    候选 c = s * clamp(round(w_j/s)+d), d in {-2..2}，digits 由 CSD 查找表给出。"""
    o, i = W.shape
    pad = (group_size - i % group_size) % group_size
    Wp = torch.nn.functional.pad(W, (0, pad))
    Xp = torch.nn.functional.pad(X, (0, pad))
    Wg = Wp.reshape(o, -1, group_size)
    Xg = Xp.reshape(Xp.shape[0], -1, group_size)
    Wq = torch.zeros_like(Wg)
    for gi in range(Wg.shape[1]):
        xg = Xg[:, gi, :]
        H = (xg.t() @ xg) / xg.shape[0] + 1e-3 * torch.eye(group_size)
        Hinv = torch.linalg.inv(H)                     # 全 [gs,gs]，不做分块近似
        s = Wg[:, gi, :].abs().amax(dim=1).clamp_min(1e-8) / QMAX   # [o] per-row
        w = Wg[:, gi, :].clone()                       # 权重单位，前序列补偿累积于此
        wq = torch.zeros_like(w)
        for j in range(group_size):
            wj = w[:, j]                               # 含补偿的当前列
            base = torch.round(wj / s).clamp(QMIN, QMAX)            # 整数网格 [o]
            best_cost, best_c = None, None
            for d in (-2, -1, 0, 1, 2):
                ci = (base + d).clamp(QMIN, QMAX)
                c = ci * s                             # 候选（权重单位）
                cost = (wj - c) ** 2 + lam * _DIG_LUT[(ci.long() - QMIN)]
                if best_cost is None:
                    best_cost, best_c = cost, c
                else:
                    m = cost < best_cost
                    best_cost = torch.where(m, cost, best_cost)
                    best_c = torch.where(m, c, best_c)
            wq[:, j] = best_c
            e = (wj - best_c) / Hinv[j, j].clamp_min(1e-12)        # GPTQ 补偿方向
            if j + 1 < group_size:
                w[:, j + 1:] -= e.unsqueeze(1) * Hinv[j, j + 1:].unsqueeze(0)
        Wq[:, gi, :] = wq
    return Wq.reshape(o, -1)[:, :i].contiguous()


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--layers", type=int, default=999)
    args = ap.parse_args()

    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    print(f"[load] {time.time()-t0:.1f}s", flush=True)
    ppl_fp = eval_perplexity(model, tok)
    print(f"[eval] FP32 ppl = {ppl_fp:.4f}", flush=True)

    t0 = time.time()
    Xs = capture_inputs(model, tok, CALIB_TEXTS)
    print(f"[calib] {len(Xs)} 层, {time.time()-t0:.1f}s", flush=True)

    layers_all = [(n, m) for n, m in model.named_modules()
                  if isinstance(m, torch.nn.Linear)]
    layers = layers_all[:args.layers]
    pristine = {n: m.weight.data.clone() for n, m in layers}   # 原始权重，供各 λ 独立量化

    # 参照：per-channel int4 RTN 的数字数
    ref_digits = 0
    ref_params = 0
    for n, m in layers:
        W = pristine[n]
        q, s = quant_row_rtn_ref(W)
        ref_digits += digit_sum(torch.round(q / s).clamp(QMIN, QMAX))
        ref_params += W.numel()
    print(f"[ref] per-channel int4 RTN: 总数字={ref_digits} 平均数字/权重={ref_digits/ref_params:.3f}",
          flush=True)

    rows = [["λ", "数字数(相对RTN)", "ppl"]]
    LAMBDAS = (0.0, 0.02, 0.05, 0.1, 0.2)
    for li, lam in enumerate(LAMBDAS):
        t0 = time.time()
        tot_digits = 0
        for name, mod in layers:
            W = pristine[name]                 # 每个 λ 都从原始权重出发，保证可比
            X = Xs[name]
            Wq = dbq_quant_layer(W, X, lam)
            s = W.abs().amax(dim=1, keepdim=True).clamp_min(1e-8) / QMAX
            tot_digits += digit_sum(torch.round(Wq / s).clamp(QMIN, QMAX))
            mod.weight.data.copy_(Wq)
        ppl = eval_perplexity(model, tok)
        print(f"[dbq λ={lam}] 数字={tot_digits} ({tot_digits/ref_digits*100:.1f}% of RTN) "
              f"ppl={ppl:.4f} ({time.time()-t0:.1f}s)", flush=True)
        rows.append([f"{lam:.2f}", f"{tot_digits/ref_digits*100:.1f}%", f"{ppl:.4f}"])
        for name, mod in layers:               # 还原权重，供下一 λ
            mod.weight.data.copy_(pristine[name])
    report("DBQ 复现（Qwen3-0.6B，int4 网格 + CSD 数字预算）", rows)
    print("\n[done]", flush=True)


if __name__ == "__main__":
    main()
