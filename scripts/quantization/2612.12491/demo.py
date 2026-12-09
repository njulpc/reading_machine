#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RAPS (arXiv:2612.12491) 复现：风险自适应答案探针提前停止。

论文核心：量化模型推理中周期性插入短"答案探针"，用轻量风险估计器
z = s_phi(q) - alpha*log2*g 自适应决定探针间隔；连续两次探针答案一致即提前停止。

本 demo 在 Qwen3-0.6B（W4 RTN 量化，模拟论文 W4A4 部署设定）上：
  1. 对推理型问题做长推理生成（baseline，设最大 token 预算）；
  2. RAPS 版：每生成 gap 个 token 插入一次探针（要求立即作答），
     连续两次探针答案一致 -> 停止并采用探针答案；
  3. 对比 token 消耗、答案一致率、风险估计器自适应间隔的效果。
诚实边界见 README：0.6B 无论文的"思考模式"强度，探针为简化版（固定初始
间隔 + 正确性一致的提前停止），风险估计器用困惑度代理演示自适应。
"""
import sys, os, re, time
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _common import (get_model_and_tokenizer, fake_quant_apply, eval_perplexity,
                     report, EVAL_TEXTS)

PROBLEMS = [
    "Q: A train travels 60 km in 45 minutes. What is its average speed in km per hour? Think step by step.",
    "Q: If 3x + 7 = 22, what is the value of x? Think step by step.",
    "Q: A shop sells apples for $2 per kilogram. How much do 4.5 kilograms cost? Think step by step.",
    "Q: What is 15% of 240? Think step by step.",
    "Q: Tom reads 12 pages per day. A book has 312 pages. How many days to finish? Think step by step.",
    "Q: The sum of two numbers is 45 and their difference is 9. What is the larger number? Think step by step.",
]

THINK_BUDGET = 96          # baseline 最大思考 token 数
PROBE_GAP0 = 24            # 初始探针间隔（风险高时间隔短）
ALPHA = 0.35               # 风险折减系数（论文 z = s - alpha*log2(g)）


def gen(model, tok, prompt, max_new, do_sample=False):
    ids = tok(prompt, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=max_new, do_sample=do_sample,
                             temperature=0.7 if do_sample else None,
                             top_p=0.9 if do_sample else None,
                             pad_token_id=tok.eos_token_id)
    new = out[0, ids["input_ids"].shape[1]:]
    return tok.decode(new, skip_special_tokens=True), len(new)


def extract_answer(text):
    m = re.findall(r"-?\d+\.?\d*", text.replace(",", ""))
    return m[-1] if m else None


def risk_score(model, tok, prompt):
    """风险估计器演示版：用 prompt 末 token hidden 的线性读出 + 长度折减。"""
    enc = tok(prompt, return_tensors="pt")
    with torch.no_grad():
        hs = model(**enc, output_hidden_states=True).hidden_states[-1][0, -1]
    s = torch.tanh(hs.float().mean() * 0.1)          # 教学版标量风险（论文为 L2 归一化 + affine readout）
    return s.item()


def raps_solve(model, tok, problem):
    """RAPS：推理中插入探针，连续两次一致即停。"""
    think, ntok = gen(model, tok, problem, PROBE_GAP0)
    g = len(think)
    prev_ans, prev_probe = None, None
    total_probe_tokens = 0
    gaps = []
    risk0 = abs(risk_score(model, tok, problem))
    while g < THINK_BUDGET:
        # 自适应间隔：z = s - alpha*log2(g)；z 越大风险越高、间隔越短
        z = risk0 - ALPHA * (g.bit_length() - 1)
        gap = max(8, min(48, int(PROBE_GAP0 * (1.0 + 1.5 * z))))
        gaps.append(gap)
        probe_prompt = problem + "\n" + think + \
            "\nBased on the reasoning so far, give ONLY the final numeric answer now."
        probe, plen = gen(model, tok, probe_prompt, 16)
        total_probe_tokens += plen
        ans = extract_answer(probe)
        if ans is not None and ans == prev_ans:
            return think, g, ans, total_probe_tokens, gaps, True
        prev_ans = ans
        more, mlen = gen(model, tok, problem + "\n" + think, min(gap, THINK_BUDGET - g))
        think += more
        g += mlen
    return think, g, extract_answer(think), total_probe_tokens, gaps, False


def main():
    torch.manual_seed(0)
    print("=" * 72)
    print("RAPS 复现 demo：W4 量化 Qwen3-0.6B + 答案探针提前停止")
    print("=" * 72)
    model, tok = get_model_and_tokenizer()

    ppl_fp = eval_perplexity(model, tok, EVAL_TEXTS[:4])
    print(f"[1] FP32 困惑度(4句): {ppl_fp:.2f}")
    stats = fake_quant_apply(model, bits=4, group_size=128, clip="mse")
    ppl_w4 = eval_perplexity(model, tok, EVAL_TEXTS[:4])
    print(f"[2] W4(mse clip, g128) 量化完成: {stats['n_layers']} 层, {stats['seconds']:.0f}s, "
          f"困惑度 {ppl_w4:.2f} (Δ {ppl_w4-ppl_fp:+.2f})")

    rows = [["问题", "baseline tokens", "RAPS tokens(含探针)", "节省", "答案一致", "提前停止"]]
    save_tot, base_tot, agree = 0, 0, 0
    for prob in PROBLEMS:
        full, n_base = gen(model, tok, prob, THINK_BUDGET)
        think, n_th, ans_r, probe_tok, gaps, stopped = raps_solve(model, tok, prob)
        raps_total = n_th + probe_tok
        a_full, a_raps = extract_answer(full), ans_r
        ok = (a_full is not None and a_full == a_raps)
        agree += ok
        save_tot += n_base - raps_total
        base_tot += n_base
        rows.append([prob[3:38] + "...", n_base, raps_total,
                     f"{(n_base-raps_total)/max(n_base,1)*100:.0f}%", "√" if ok else "x",
                     "√" if stopped else "x"])
    report("RAPS vs baseline（W4 量化模型，思考预算 96 tokens）", rows)
    print(f"\n[3] 汇总: 平均节省 {save_tot/max(base_tot,1)*100:.1f}% token，"
          f"探针答案一致 {agree}/{len(PROBLEMS)}")
    print("完成。限制：0.6B 无思考模式、探针/风险器为教学版（见 README）。")


if __name__ == "__main__":
    main()
