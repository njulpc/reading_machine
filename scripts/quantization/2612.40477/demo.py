#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现 arXiv:2612.40477（KVSteer）核心动机与方法。

论文核心：稀疏 MoE 上，局部 KV 重建误差小的层组端到端功能收益不一定大；
同一层组提精度在不同配置下效果方向都可能相反——
因此应直接在完整配置上按功能反馈搜索精度分配（认证候选消除+共享前缀复用）。

本 demo 在 Qwen3-0.6B（dense，28 层分 4 个层组）上验证：
  1) 逐层 KV 4-bit 量化的"局部重建误差"与"端到端 ppl 变化"排名错位（动机复现）；
  2) 固定总预算下，"按局部误差贪心分配" vs "按实测功能反馈贪心分配"的 ppl 对比
     （KVSteer 思想的缩小版，穷举/贪心搜索真实执行反馈）。
环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）。
"""
import json
import math
import os
import sys
import time

import torch
import torch.nn.functional as F

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.dirname(_HERE))
from _common import EVAL_TEXTS, get_model_and_tokenizer

torch.manual_seed(0)
N_LAYERS = 28
GROUPS = [(0, 7), (7, 14), (14, 21), (21, 28)]
BIT_CHOICES = (2, 4)          # 每组 KV 可选 2-bit 或 4-bit
# 组内 4 组、平均 3-bit 预算 → 两组 4-bit + 两组 2-bit


def quant_kv(t, bits):
    """对称 per-token(最后一维 d_head 分组 64) absmax 假量化。 t: [B,H,T,dh]"""
    g = 64
    shape = t.shape
    pad = (g - shape[-1] % g) % g
    tp = F.pad(t, (0, pad))
    tp = tp.reshape(*shape[:-1], -1, g)
    qmax = 2 ** (bits - 1) - 1
    s = tp.abs().amax(-1, keepdim=True).clamp_min(1e-8) / qmax
    q = (tp / s).round().clamp(-qmax - 1, qmax) * s
    return q.reshape(*shape[:-1], -1)[..., :shape[-1]]


class KVQuantWrapper:
    """monkey-patch 每层 attention 的 k/v 量化（bits 为长度 N_LAYERS 的列表）。"""

    def __init__(self, model, bits_per_layer):
        self.model = model
        self.bits = bits_per_layer
        self.hooks = []

    def __enter__(self):
        for li, layer in enumerate(self.model.model.layers):
            attn = layer.self_attn

            def make_fwd(attn, bits):
                orig_fwd = attn.forward

                def fwd(*args, **kwargs):
                    out = orig_fwd(*args, **kwargs)
                    return out
                return fwd
            # 更直接：patch k_proj/v_proj 输出
            b = self.bits[li]
            if b < 16:
                attn._patch_bits = b
                h1 = attn.k_proj.register_forward_hook(
                    lambda m, i, o, b=b: o.copy_(quant_kv(o, b)) if isinstance(o, torch.Tensor) else o)
                h2 = attn.v_proj.register_forward_hook(
                    lambda m, i, o, b=b: o.copy_(quant_kv(o, b)) if isinstance(o, torch.Tensor) else o)
                self.hooks.extend([h1, h2])
        return self

    def __exit__(self, *a):
        for h in self.hooks:
            h.remove()
        self.hooks = []


@torch.no_grad()
def eval_ppl(model, tok, texts, max_len=48):
    loss_sum, tok_sum = 0.0, 0
    for t in texts:
        enc = tok(t, return_tensors="pt", truncation=True, max_length=max_len)
        out = model(**enc, labels=enc["input_ids"])
        n = enc["input_ids"].numel() - 1
        if n > 0:
            loss_sum += out.loss.item() * n
            tok_sum += n
    return math.exp(loss_sum / max(tok_sum, 1))


def main():
    t0 = time.time()
    model, tok = get_model_and_tokenizer()
    out = {}

    # 参考 ppl
    with KVQuantWrapper(model, [16] * N_LAYERS):
        ppl_ref = eval_ppl(model, tok, EVAL_TEXTS)
    print(f"参考 ppl (KV全精度): {ppl_ref:.3f}")

    # 1) 逐组量化：局部误差 vs 功能影响
    print("\n== 1) 局部 KV 重建误差 vs 端到端 ppl（动机验证） ==")
    local_err, ppl_when = {}, {}
    calib = tok(EVAL_TEXTS[0], return_tensors="pt", truncation=True, max_length=64)
    for gi, (a, b) in enumerate(GROUPS):
        bits = [16] * N_LAYERS
        for li in range(a, b):
            bits[li] = 4
        # 局部误差：先在无量化 pass 中测干净 K/V 的 4-bit 重建 NMSE
        errs = []
        hooks = []
        for li in range(a, b):
            attn = model.model.layers[li].self_attn
            for proj in ("k_proj", "v_proj"):
                def hook(m, i, o, errs=errs):
                    errs.append(float(((quant_kv(o.clone(), 4) - o) ** 2).mean() / (o ** 2).mean()))
                hooks.append(getattr(attn, proj).register_forward_hook(hook))
        model(**calib)
        for h in hooks:
            h.remove()
        local_err[gi] = sum(errs) / len(errs)
        # 端到端 ppl：量化该组后实测
        with KVQuantWrapper(model, bits):
            ppl_when[gi] = eval_ppl(model, tok, EVAL_TEXTS)
        print(f"   组{gi} (层{a}-{b-1}): 局部NMSE={local_err[gi]:.5f}  ppl={ppl_when[gi]:.3f} (Δ={ppl_when[gi]-ppl_ref:+.3f})",
              flush=True)
    rank_local = sorted(local_err, key=lambda g: local_err[g])
    rank_func = sorted(ppl_when, key=lambda g: -(ppl_when[g] - ppl_ref))   # 伤害大的在前
    print(f"   局部误差排名(小→大): {rank_local}")
    print(f"   功能伤害排名(大→小): {rank_func}")
    agree = rank_local == rank_func[::-1]
    print(f"   排名一致? {'是（本模型上局部误差是可靠代理）' if agree else '否——与论文动机一致：局部误差≠功能收益'}")

    # 2) 预算分配：总预算 12 bit（4组×3bit 平均）= 两组4bit+两组2bit
    print("\n== 2) 固定预算 12-bit：局部误差贪心 vs 功能反馈搜索 ==")
    import itertools
    best_local, best_func = None, None
    results = {}
    for combo in itertools.product(BIT_CHOICES, repeat=4):
        if sum(combo) != 12:
            continue
        bits = [16] * N_LAYERS
        for gi, (a, b) in enumerate(GROUPS):
            for li in range(a, b):
                bits[li] = combo[gi]
        with KVQuantWrapper(model, bits):
            p = eval_ppl(model, tok, EVAL_TEXTS)
        results[str(combo)] = p
        print(f"   配置 {combo}: ppl={p:.3f}", flush=True)
    # 局部误差贪心：把 4-bit 给局部误差最小的两组
    greedy_local = tuple(4 if g in rank_local[:2] else 2 for g in range(4))
    # 功能最优（搜索得到）
    best_cfg = min(results, key=results.get)
    out = {"ppl_ref": ppl_ref, "local_err": local_err, "ppl_when_group_quant": ppl_when,
           "search": results, "greedy_local_cfg": greedy_local,
           "greedy_local_ppl": results.get(str(greedy_local)),
           "best_cfg": best_cfg, "best_ppl": results[best_cfg],
           "elapsed_s": time.time() - t0}
    print(f"\n   局部误差贪心 {greedy_local}: ppl={results.get(str(greedy_local)):.3f}")
    print(f"   功能搜索最优 {best_cfg}: ppl={results[best_cfg]:.3f}")
    json.dump(out, open(os.path.join(_HERE, "results.json"), "w"), ensure_ascii=False, indent=1)
    print(f"\n[done] {time.time()-t0:.0f}s")
    print("对照论文：KVSteer 按功能反馈搜索，5-bit 下平均 KL 较最强基线 −7.2%、3.31× 前向加速")


if __name__ == "__main__":
    main()
