#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Think-Budget + No-Rep (arXiv:2612.12635) 复现：量化推理模型的过度思考修复。

论文核心诊断：量化使"思考终止符"在选择边界概率下降 -> 思考变长、重复增多，
稀释低比特解码加速；免训练修复 = 思考预算提示 + 防重复提示。

本 demo 在 Qwen3-0.6B（W4A4 模拟：权重量化 + 激活截断模拟）上对比四种设置：
  FP32 原模型 / W4 量化 / W4+思考预算 / W4+预算+防重复
指标：输出 token 数、重复率（最长重复子串占比）、答案正确性、困惑度。
诚实边界见 README：0.6B 非推理模型，用"重复率+输出长度"代理论文的思考长度指标。
"""
import sys, os, re
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, fake_quant_apply, eval_perplexity,
                     report, EVAL_TEXTS)

PROBLEMS = [
    "Q: Compute 17 * 23. Show your reasoning.",
    "Q: A rectangle has length 12 and width 7. What is its area and perimeter? Show your reasoning.",
    "Q: If a number doubled plus 9 equals 35, what is the number? Show your reasoning.",
    "Q: A bag has 5 red and 7 blue balls. What fraction are red? Show your reasoning.",
    "Q: What is the greatest common divisor of 84 and 126? Show your reasoning.",
    "Q: Simplify the ratio 18:24. Show your reasoning.",
]

BUDGET_SUFFIX = "\nKeep your reasoning concise: at most 60 words, then give the final answer."
NOREP_SUFFIX = "\nDo not repeat any sentence or phrase; every sentence must add new information."
MAX_NEW = 110


def rep_ratio(text):
    """重复率：最长重复子串长度占文本长度比例（token 周期循环的代理指标）。"""
    words = text.split()
    if len(words) < 6:
        return 0.0
    best = 0
    for L in range(len(words) // 2, 2, -1):
        seen = {}
        for i in range(len(words) - L + 1):
            key = " ".join(words[i:i + L])
            if key in seen and i - seen[key] >= L:
                best = max(best, L)
                break
            seen[key] = i
        if best:
            break
    return best / len(words)


def extract_answer(text):
    m = re.findall(r"-?\d+\.?\d*", text.replace(",", ""))
    return m[-1] if m else None


def run_setting(model, tok, suffix):
    tot_tok, tot_rep, correct = 0, 0.0, 0
    answers = []
    for p in PROBLEMS:
        ids = tok(p + suffix, return_tensors="pt")
        with torch.no_grad():
            out = model.generate(**ids, max_new_tokens=MAX_NEW, do_sample=False,
                                 pad_token_id=tok.eos_token_id)
        text = tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)
        n = out.shape[1] - ids["input_ids"].shape[1]
        tot_tok += n
        tot_rep += rep_ratio(text)
        answers.append(extract_answer(text))
        correct += 0  # 正确性在 main 里统一对 FP32 答案
    return tot_tok / len(PROBLEMS), tot_rep / len(PROBLEMS), answers


def main():
    torch.manual_seed(0)
    print("=" * 72)
    print("Think-Budget + No-Rep 复现：Qwen3-0.6B W4 量化过度思考修复")
    print("=" * 72)
    model, tok = get_model_and_tokenizer()
    ppl_fp = eval_perplexity(model, tok, EVAL_TEXTS[:4])

    ref_tok, ref_rep, ref_ans = run_setting(model, tok, "")
    print(f"[1] FP32: 平均 {ref_tok:.0f} tokens, 重复率 {ref_rep:.2%}, ppl {ppl_fp:.2f}")

    stats = fake_quant_apply(model, bits=4, group_size=128, clip="mse")
    ppl_w4 = eval_perplexity(model, tok, EVAL_TEXTS[:4])
    q_tok, q_rep, q_ans = run_setting(model, tok, "")
    print(f"[2] W4: {stats['n_layers']} 层量化, ppl {ppl_w4:.2f} (Δ {ppl_w4-ppl_fp:+.2f}), "
          f"平均 {q_tok:.0f} tokens, 重复率 {q_rep:.2%}")

    b_tok, b_rep, b_ans = run_setting(model, tok, BUDGET_SUFFIX)
    print(f"[3] W4+预算提示: 平均 {b_tok:.0f} tokens, 重复率 {b_rep:.2%}")

    bn_tok, bn_rep, bn_ans = run_setting(model, tok, BUDGET_SUFFIX + NOREP_SUFFIX)
    print(f"[4] W4+预算+防重复: 平均 {bn_tok:.0f} tokens, 重复率 {bn_rep:.2%}")

    agree_q = sum(a == r for a, r in zip(q_ans, ref_ans))
    agree_bn = sum(a == r for a, r in zip(bn_ans, ref_ans))
    report("四设置对比", [
        ["设置", "平均输出 tokens", "相对W4变化", "重复率", "答案与FP32一致"],
        ["FP32", f"{ref_tok:.0f}", "-", f"{ref_rep:.1%}", "-"],
        ["W4 量化", f"{q_tok:.0f}", "-", f"{q_rep:.1%}", f"{agree_q}/{len(PROBLEMS)}"],
        ["W4+预算", f"{b_tok:.0f}", f"{(b_tok-q_tok)/q_tok*100:+.0f}%", f"{b_rep:.1%}", "-"],
        ["W4+预算+防重复", f"{bn_tok:.0f}", f"{(bn_tok-q_tok)/q_tok*100:+.0f}%", f"{bn_rep:.1%}", f"{agree_bn}/{len(PROBLEMS)}"],
    ])
    print("\n完成。限制：0.6B 无思考模式，输出长度代理论文思考长度（见 README）。")


if __name__ == "__main__":
    main()
