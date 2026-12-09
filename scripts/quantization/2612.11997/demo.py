#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""How Compression Breaks Long CoT (arXiv:2612.11997) 复现：3-bit 行为退化诊断。

论文核心：3-bit 权重量化或 50% 稀疏使"不终止"在 48/49 组合显著上升；
失败分型：剪枝/未校准 3-bit 为 token 周期循环（加倍预算仅多解 1%），
GPTQ 3-bit 为无循环长轨迹漂移；因果循环检测器以少 29–64% token
逼近强迫作答精度。

本 demo 在 Qwen3-0.6B 上缩小复现：
  1. RTN 3-bit（未校准）/ RTN 3-bit + MSE 校准裁剪（类 GPTQ 校准代理）/ FP32；
  2. CoT 型推理问题，最大预算 96 tokens，统计不终止率；
  3. token 周期循环检测（后缀周期检测）统计循环型失败比例；
  4. 循环检测器干预版：检测循环即强制截断，比较 token 消耗与答案可得率。
诚实边界见 README：0.6B 规模与论文 6 推理模型不同，绝对数值不可比，只验证趋势方向。
"""
import sys, os, re
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, fake_quant_apply, eval_perplexity,
                     report, EVAL_TEXTS)

PROBLEMS = [
    "Q: Compute 123 + 456 + 789. Think step by step.",
    "Q: A number is doubled, then increased by 11 to get 53. Find the number. Think step by step.",
    "Q: What is 7 factorial divided by 5 factorial? Think step by step.",
    "Q: A car travels 150 km in 2 hours, then 90 km in 1 hour. Average speed? Think step by step.",
    "Q: If today is Wednesday, what day of the week is it after 100 days? Think step by step.",
    "Q: The perimeter of a square is 48 cm. What is its area? Think step by step.",
    "Q: A pool fills in 6 hours with pump A and 3 hours with pump B. Both together? Think step by step.",
    "Q: How many integers between 1 and 100 are divisible by 3 or 5? Think step by step.",
]
MAX_NEW = 96


def has_cycle(tokens, min_p=3, max_p=24):
    """token 周期循环检测：末段是否存在长度 p 的重复周期。"""
    n = len(tokens)
    if n < 2 * min_p:
        return False, 0
    tail = tokens[-2 * max_p:]
    for p in range(min_p, max_p + 1):
        if len(tail) >= 2 * p and all(tail[-i] == tail[-i - p] for i in range(1, p + 1)):
            return True, p
    return False, 0


def extract_answer(text):
    m = re.findall(r"-?\d+\.?\d*", text.replace(",", ""))
    return m[-1] if m else None


def run(model, tok, problems, detector=False):
    n_nont, n_cyc, tok_used, tok_saved, ans_got = 0, 0, 0, 0, 0
    for p in problems:
        ids = tok(p, return_tensors="pt")
        cur = ids["input_ids"]
        gen_ids, hit_cap, cyc = [], False, False
        for step in range(MAX_NEW):
            with torch.no_grad():
                nxt = model(cur).logits[0, -1].argmax()
            gen_ids.append(nxt.item())
            cur = torch.cat([cur, nxt.view(1, 1)], 1)
            c, period = has_cycle(gen_ids)
            if c:
                cyc = True
                if detector:
                    break  # 循环检测器干预：立即截断
        hit_cap = len(gen_ids) >= MAX_NEW
        n_nont += hit_cap
        n_cyc += cyc
        tok_used += len(gen_ids)
        tok_saved += MAX_NEW - len(gen_ids) if detector else 0
        ans_got += extract_answer(tok.decode(gen_ids, skip_special_tokens=True)) is not None
    n = len(problems)
    return {"nonterm": n_nont / n, "cycle": n_cyc / n, "tok": tok_used / n,
            "saved": tok_saved / n, "ans": ans_got / n}


def main():
    torch.manual_seed(0)
    print("=" * 72)
    print("压缩破坏长 CoT 复现：Qwen3-0.6B 3-bit 行为退化与循环检测")
    print("=" * 72)
    rows = [["配置", "不终止率", "循环型失败率", "平均tokens", "答案可得率", "困惑度Δ"]]
    base = None

    for label, bits, clip in [("FP32", None, None),
                              ("RTN 3-bit 未校准", 3, "absmax"),
                              ("3-bit MSE校准(类GPTQ代理)", 3, "mse"),
                              ("RTN 4-bit MSE校准", 4, "mse")]:
        model, tok = get_model_and_tokenizer()
        if bits:
            fake_quant_apply(model, bits=bits, group_size=128, clip=clip)
        ppl = eval_perplexity(model, tok, EVAL_TEXTS[:4])
        r = run(model, tok, PROBLEMS)
        if base is None:
            base = ppl
        rows.append([label, f"{r['nonterm']:.0%}", f"{r['cycle']:.0%}",
                     f"{r['tok']:.0f}", f"{r['ans']:.0%}", f"{ppl-base:+.2f}"])
        print(f"[{label}] 不终止 {r['nonterm']:.0%}, 循环 {r['cycle']:.0%}, "
              f"tokens {r['tok']:.0f}, 答案 {r['ans']:.0%}, ppl Δ {ppl-base:+.2f}", flush=True)
        del model

    report("行为退化对比（8 题，预算 96 tokens，贪心解码）", rows)

    # 循环检测器干预版（在 3-bit 未校准上）
    model, tok = get_model_and_tokenizer()
    fake_quant_apply(model, bits=3, group_size=128, clip="absmax")
    r_det = run(model, tok, PROBLEMS, detector=True)
    r_full = run(model, tok, PROBLEMS, detector=False)
    report("因果循环检测器干预效果（3-bit 未校准）", [
        ["模式", "平均tokens", "相对节省", "答案可得率"],
        ["无干预", f"{r_full['tok']:.0f}", "-", f"{r_full['ans']:.0%}"],
        ["检测即截断", f"{r_det['tok']:.0f}", f"{(r_full['tok']-r_det['tok'])/r_full['tok']:.0%}", f"{r_det['ans']:.0%}"],
    ])
    print("\n完成。规模差异限制见 README（论文为 6 推理模型 84 组合）。")


if __name__ == "__main__":
    main()
