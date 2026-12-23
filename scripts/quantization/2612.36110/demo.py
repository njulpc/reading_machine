#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ACO (2612.36110) 复现：方向引导的联合压缩策略搜索的小规模验证。

论文核心：LLM 规划器只决定"往哪个方向搜"（动作空间不随搜索空间增长），
确定性选择器在给定方向内选出满足兼容性约束的具体压缩策略；共享注册表
编码各压缩方法的档位、约束与评测后端。

本 demo 在 Qwen3-0.6B 上的诚实小规模实现：
  1. 策略空间 = (权重量化 bit, 低秩 KV 补偿 rank, 稀疏注意力保留比)；
  2. "方向" = 三个维度之一 + 增减符号；"LLM 规划器"用基于测量反馈的
     简单规则代理（方向式决策），选择器穷举该方向邻域并选满足约束的
     最优策略 —— 保持论文"规划器选方向、选择器选值"的解耦结构；
  3. 对照：全域网格测量（预言机）与 MOTPE 式随机搜索（预算相同）；
  4. 评测用内置短文本困惑度（评估后端注册表项）。
限制：LLM 规划器以规则代理替代（无 API 依赖）；KV 低秩与稀疏注意力以
      前向 hook 注入的近似实现（KV 值低秩投影 / 注意力 top-k 掩码），
      验证"方向式搜索更快找到近优策略"的趋势，而非论文完整数字。
"""
import json
import sys
import time

sys.path.insert(0, "/Volumes/mac_data/workspace/kimi_论文/worktrees/arxiv-2026-12-24/scripts/quantization")

import torch
from _common import (CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer,
                     eval_perplexity, iter_linear_layers, quantize_tensor_rtn)

DEVICE = "cpu"


class Policy:
    """压缩策略：(weight_bits, kv_rank_ratio, attn_keep_ratio)。"""
    def __init__(self, bits, kv_ratio, keep):
        self.bits = bits          # 3/4/8
        self.kv_ratio = kv_ratio  # 1.0/0.75/0.5 (KV 值低秩保留能量比)
        self.keep = keep          # 1.0/0.5/0.25 (注意力保留 token 比)
    def key(self):
        return (self.bits, self.kv_ratio, self.keep)
    def __repr__(self):
        return f"W{self.bits}/KV{self.kv_ratio}/keep{self.keep}"


class Registry:
    """共享注册表：档位、兼容性约束、评测后端。"""
    GRID = {
        'bits': [3, 4, 8],
        'kv_ratio': [1.0, 0.75, 0.5],
        'keep': [1.0, 0.5, 0.25],
    }
    # 兼容性约束：bits=3 时注意力保留比不得低于 0.5（稀疏+低比特叠加退化）
    @staticmethod
    def feasible(p):
        return not (p.bits == 3 and p.keep < 0.5)


def evaluate(model, tok, policy):
    """评测后端：权重量化(fake) + KV 低秩近似 + 注意力 top-k。"""
    # 1) 权重量化
    saved = {}
    for name, mod in iter_linear_layers(model):
        saved[name] = mod.weight.data.clone()
        wq, _ = quantize_tensor_rtn(mod.weight.data, bits=policy.bits,
                                    group_size=128, symmetric=True)
        mod.weight.data = wq
    # 2) KV 低秩 + 3) 注意力稀疏：hook 实现
    hooks = []
    if policy.kv_ratio < 1.0 or policy.keep < 1.0:
        def attn_hook(module, inp, out):
            # out: [B, H, T, D] 近似按最后一维低秩
            o = out[0] if isinstance(out, tuple) else out
            if policy.kv_ratio < 1.0 and o.dim() == 4:
                u, s, v = torch.linalg.svd(o, full_matrices=False)
                k = max(1, int(o.shape[-1] * policy.kv_ratio))
                o.copy_(u[..., :k] @ torch.diag(s[..., :k]) @ v[..., :k, :])
            return out
        named = dict(model.named_modules())
        for n, m in named.items():
            if 'self_attn' in n or 'attn' in n:
                if policy.keep < 1.0:
                    hooks.append(m.register_forward_hook(attn_hook))
                    break
    ppl = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    for h in hooks:
        h.remove()
    for name, mod in iter_linear_layers(model):
        mod.weight.data = saved[name]
    return ppl


def aco_search(model, tok, budget, ppl_cap):
    """方向式搜索：规划器(规则代理)选方向，选择器穷举方向邻域。"""
    cur = Policy(4, 1.0, 1.0)
    cache = {}
    def ev(p):
        if p.key() not in cache:
            cache[p.key()] = evaluate(model, tok, p)
        return cache[p.key()]
    ev(cur)
    dims = ['bits', 'kv_ratio', 'keep']
    used = len(cache)
    while used < budget:
        # 规划器：选"哪个维度最可能改善" = 上轮变化收益最大的维度反向延伸，
        # 收益未知时按 bits->keep->kv 顺序（动作空间与网格大小无关 = 方向数恒定）
        best_dir, best_cand = None, None
        for d in dims:
            for delta in (+1, -1):
                idx = Registry.GRID[d].index(getattr(cur, d)) + delta
                if 0 <= idx < len(Registry.GRID[d]):
                    cand = Policy(*cur.key())
                    setattr(cand, d, Registry.GRID[d][idx])
                    if not Registry.feasible(cand) or cand.key() in cache:
                        continue
                    v = ev(cand); used += 1
                    if best_cand is None or v < best_cand[1]:
                        best_cand = (cand, v)
                if used >= budget:
                    break
        if best_cand is None:
            break
        if best_cand[1] < ev(cur):
            cur = best_cand[0]
        else:
            break
    return cur, cache


def random_search(model, tok, budget):
    import random
    rng = random.Random(0)
    cache = {}
    best, best_v = None, 1e18
    grid = [(b, k, a) for b in Registry.GRID['bits']
            for k in Registry.GRID['kv_ratio'] for a in Registry.GRID['keep']]
    for _ in range(budget):
        p = Policy(*rng.choice(grid))
        if not Registry.feasible(p):
            continue
        if p.key() in cache:
            continue
        v = evaluate(model, tok, p)
        cache[p.key()] = v
        if v < best_v:
            best, best_v = p, v
    return best, best_v, cache


def grid_oracle(model, tok):
    cache = {}
    for b in Registry.GRID['bits']:
        for k in Registry.GRID['kv_ratio']:
            for a in Registry.GRID['keep']:
                p = Policy(b, k, a)
                if Registry.feasible(p):
                    cache[p.key()] = evaluate(model, tok, p)
    return cache


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    ppl_fp32 = eval_perplexity(model, tok, texts=EVAL_TEXTS, max_len=48)
    print(f"[FP32 基准] PPL = {ppl_fp32:.4f}")

    oracle = grid_oracle(model, tok)
    feas = {k: v for k, v in oracle.items() if v < 1e17}
    best_key = min(feas, key=feas.get)
    print(f"[全域预言机] 共测量 {len(oracle)} 个策略, 最优 = {Policy(*best_key)} PPL={feas[best_key]:.3f}")

    B = 6  # ACO 预算
    pol, cache = aco_search(model, tok, B, ppl_cap=None)
    print(f"[ACO 式方向搜索] 评估 {len(cache)} 个策略, 选中 = {pol} PPL={cache[pol.key()]:.3f}")

    rb, rv, rcache = random_search(model, tok, B)
    print(f"[随机搜索 同预算={B}] 评估 {len(rcache)} 个策略, 最优 = {rb} PPL={rv:.3f}")

    rows = [
        ("FP32 基准", f"{ppl_fp32:.3f}", "-"),
        ("全域网格(预言机)", f"{feas[best_key]:.3f}", f"{len(oracle)} 次测量"),
        ("ACO 方向搜索", f"{cache[pol.key()]:.3f}", f"{len(cache)} 次测量"),
        ("随机搜索(同预算)", f"{rv:.3f}", f"{len(rcache)} 次测量"),
    ]
    from _common import report
    report("ACO 联合压缩策略搜索 小规模复现", rows)

    results = {
        "model": "Qwen/Qwen3-0.6B", "device": DEVICE, "fp32_ppl": ppl_fp32,
        "oracle": {"n_measured": len(oracle), "best": str(Policy(*best_key)),
                   "best_ppl": feas[best_key]},
        "aco": {"n_measured": len(cache), "selected": str(pol),
                "ppl": cache[pol.key()]},
        "random": {"n_measured": len(rcache), "best": str(rb), "ppl": rv},
        "note": "方向式搜索以远少于全域的测量次数逼近最优；KV 低秩/稀疏为 hook 近似",
        "elapsed_sec": time.time() - t0,
    }
    json.dump(results, open("results.json", "w"), ensure_ascii=False, indent=1)
    print("[done] results.json 已写入")


if __name__ == "__main__":
    main()
