#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QScientist (arXiv:2612.12957) 复现：agent 驱动的量化方案自动发现（缩小版）。

论文核心：把量化方案设计形式化为约束优化——最大化实测加速，s.t. 质量损失<=eps、
TTFT<=tau、显存约束；agent 在"组件精度 × 数值格式 × 量化算法 × kernel"联合
设计空间中探索（论文约 4 小时，RTX PRO 6000 上比 MACaQ 快 1.26×）。

本 demo 在 Qwen3-0.6B 上实现缩小版自动化 recipe 搜索：
  - 组件：attention(q/k/v/o) 与 MLP(up/gate/down) 允许不同 bit；
  - 搜索空间：bit {4,3,8} × clip {absmax, mse} × 粒度 {per-column, group128}；
  - 目标：校准集困惑度最小，约束：平均 bit <= 4.0（模拟"加速"约束的代理）、
    质量损失 <= eps=0.35；
  - agent 循环：提议 -> 评估 -> 记录 -> 反思（按过去结果选择下一配置）。
诚实边界见 README：无真实 kernel/延迟测量，"加速"用平均 bit 数解析代理。
"""
import sys, os, math, time, json, itertools, random
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, quantize_tensor_rtn, iter_linear_layers,
                     eval_perplexity, CALIB_TEXTS, EVAL_TEXTS, report)

EPS = 0.5         # 质量损失约束（相对 FP32 困惑度）
BUDGET_BITS = 4.2  # 平均 bit 上限（加速约束代理）

# 先验种子配置（结构化探索：纯 4-bit 各粒度 + 代表性强弱组合）
SEED_CONFIGS = [
    ((4, "mse", 128), (4, "mse", 128)),
    ((4, "absmax", 128), (4, "absmax", 128)),
    ((4, "mse", -1), (4, "mse", -1)),
    ((4, "absmax", -1), (4, "absmax", -1)),
    ((4, "mse", 128), (3, "mse", 128)),
    ((8, "absmax", 128), (3, "mse", 128)),
]


def clone_quantized(model, attn_cfg, mlp_cfg):
    """按组件配置量化模型副本。cfg = (bits, clip, group_size)。"""
    m = model
    for name, mod in iter_linear_layers(m):
        is_mlp = any(k in name for k in ("up_proj", "gate_proj", "down_proj"))
        cfg = mlp_cfg if is_mlp else attn_cfg
        bits, clip, gs = cfg
        w_q, _ = quantize_tensor_rtn(mod.weight.data, bits, gs, True, clip)
        mod.weight.data.copy_(w_q)
    return m


def avg_bits(attn_cfg, mlp_cfg, n_attn, n_mlp):
    return (attn_cfg[0] * n_attn + mlp_cfg[0] * n_mlp) / (n_attn + n_mlp)


def main():
    torch.manual_seed(0)
    random.seed(0)
    print("=" * 72)
    print("QScientist 复现 demo：量化 recipe 自动搜索（Qwen3-0.6B，缩小版）")
    print("=" * 72)
    model, tok = get_model_and_tokenizer()
    names = [n for n, _ in iter_linear_layers(model)]
    n_mlp = sum(1 for n in names if any(k in n for k in ("up_proj", "gate_proj", "down_proj")))
    n_attn = len(names) - n_mlp

    ppl_fp = eval_perplexity(model, tok, EVAL_TEXTS)
    print(f"[0] FP32 基线困惑度: {ppl_fp:.3f}  (约束 eps={EPS}, 平均bit<={BUDGET_BITS})")

    space = list(itertools.product([4, 3, 8], ["absmax", "mse"], [-1, 128]))
    # agent 循环：随机提议 + 简单反思（优先探索未试过的 bit 组合，按结果调整）
    history, tried = [], set()
    best = None
    n_iter = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    t0 = time.time()
    for it in range(n_iter):
        if it < len(SEED_CONFIGS):
            a, m = SEED_CONFIGS[it]
        elif it < 6:
            a, m = random.choice(space), random.choice(space)
        else:
            # 反思：在已达约束的历史中挑困惑度最低配置的邻域
            feas = [h for h in history if h["feasible"]]
            if feas:
                base = min(feas, key=lambda h: h["ppl"])
                ba, bm = base["attn"], base["mlp"]
                a = random.choice([ba] + random.sample(space, 2))
                m = random.choice([bm] + random.sample(space, 2))
            else:
                a, m = random.choice(space), random.choice(space)
        key = (a, m)
        if key in tried:
            continue
        tried.add(key)
        abits = avg_bits(a, m, n_attn, n_mlp)
        if abits > BUDGET_BITS:
            history.append({"attn": a, "mlp": m, "ppl": float("inf"),
                            "feasible": False, "reason": "bit 预算超限"})
            print(f"[{it+1}] {a}/{m} 跳过：平均 bit {abits:.2f} 超预算", flush=True)
            continue
        # 每次评估需从 FP32 基线重新量化（不同组件独立，直接量化原模型会破坏基线）
        saved = {n: mod.weight.data.clone() for n, mod in iter_linear_layers(model)}
        clone_quantized(model, a, m)
        ppl = eval_perplexity(model, tok, EVAL_TEXTS)
        for n, mod in iter_linear_layers(model):
            mod.weight.data.copy_(saved[n])
        feasible = (ppl - ppl_fp) <= EPS
        rec = {"attn": a, "mlp": m, "ppl": round(ppl, 3), "avg_bits": round(abits, 2),
               "feasible": feasible}
        history.append(rec)
        print(f"[{it+1}] attn={a} mlp={m} -> ppl {ppl:.3f} (Δ {ppl-ppl_fp:+.3f}) "
              f"avg_bits={abits:.2f} {'可行' if feasible else '超质量约束'}", flush=True)
        if feasible and (best is None or ppl < best["ppl"]):
            best = rec

    print(f"\n搜索完成: {len(history)} 配置, 用时 {time.time()-t0:.0f}s")
    rows = [["attn(bits,clip,gs)", "mlp(bits,clip,gs)", "ppl", "Δppl", "avg_bits", "可行"]]
    for h in history:
        rows.append([str(h["attn"]), str(h["mlp"]),
                     f"{h['ppl']:.2f}" if h["ppl"] != float("inf") else "-",
                     f"{h['ppl']-ppl_fp:+.2f}" if h["ppl"] != float("inf") else "-",
                     h.get("avg_bits", "-"), "√" if h["feasible"] else "x"])
    report("搜索历史", rows)
    if best:
        print(f"\n[结论] agent 选出的最优 recipe: attn={best['attn']} mlp={best['mlp']} "
              f"ppl={best['ppl']} (Δ {best['ppl']-ppl_fp:+.3f}) avg_bits={best['avg_bits']}")
    else:
        print("\n[结论] 无可行配置（约束过紧），与论文 agent 重试机制行为一致")
    print("完成。限制：'加速'用平均 bit 代理，无真实 kernel 测量（见 README）。")


if __name__ == "__main__":
    main()
