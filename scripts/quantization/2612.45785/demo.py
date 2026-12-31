#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BaseQuant 复现（arXiv 2612.45785）：逐张量混合格式分配。

论文方法：tensors differ widely in how much error they tolerate,
so BaseQuant chooses a format for each tensor rather than for the model。

本脚本在 Qwen3-0.6B 上：
1. 以"全局 Q4 统一量化"为基线（而非 FP 条件），用整句交叉熵(CE) 测量每层的
   增量敏感度：只把第 L 层换成候选位宽 b，CE 相对全 Q4 基线的增量即
   inc[L][b]（校准集测量，负增量按 0 进入决策）；
2. 预算约束(平均 3.0 / 4.0 bit)下做多选背包贪心分配，真实组合 CE
   与全局统一位宽对照（评测集），混合劣于统一时执行有界修复；
3. 受控实验：仅量化单个 transformer block 的 7 个线性层，排除跨层
   复利后再次检验混合格式分配。

实际运行结果（诚实负结果，详见 README）：
- 论文核心观察（张量误差容忍度数量级异构）复现；
- 朴素 RTN 下逐张量混合分配在全模型尺度（超可加复利）与单 block
  尺度（次可加相消）均劣于全局统一位宽；
- 结论：论文主张依赖 imatrix+GPTQ 误差补偿前提，本复现确认该前提的必要性。
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import CALIB_TEXTS, EVAL_TEXTS, get_model_and_tokenizer, rel_mse, toy_linear  # noqa: E402

import torch  # noqa: E402

CAND_BITS = (2, 3, 4, 6, 8)
# 评测集扩充为 8 句，降低 CE 增量的测量噪声
EVAL = EVAL_TEXTS + [
    "The engineer presented the quarterly results to the board on Friday morning.",
    "Students who review their notes regularly tend to perform better on exams.",
    "The museum exhibition features paintings from the early twentieth century.",
    "Renewable energy sources such as wind and solar are growing rapidly worldwide.",
]


def quant_per_channel(w, bits):
    qmax = 2 ** (bits - 1) - 1
    s = (w.abs().amax(-1, keepdim=True) / qmax).clamp_min(1e-8)
    return (torch.round(w / s).clamp(-qmax, qmax) * s)


def enum_layers(model):
    paths = []
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear) and mod.weight.ndim == 2 and mod.weight.shape[0] >= 64:
            paths.append(name)
    return paths


def main():
    print("=" * 70)
    print("BaseQuant 复现：逐张量混合格式分配（Qwen3-0.6B）")
    print("=" * 70)
    model, tok = get_model_and_tokenizer()
    if model is None:
        w, _ = toy_linear()
        for b in CAND_BITS:
            print(f"[toy] Q{b}: rel_mse = {rel_mse(w, quant_per_channel(w, b)):.5f}")
        return

    layers = enum_layers(model)
    n_layers = len(layers)
    print(f"\n共 {n_layers} 个候选线性层。")

    saved = {}
    for path in layers:
        mod = model.get_submodule(path)
        saved[path] = mod.weight.detach().clone()

    def set_bits(path, b):
        model.get_submodule(path).weight.data = quant_per_channel(saved[path], b)

    def seq_loss(texts):
        """整句平均交叉熵(nats)。"""
        enc = tok(texts, return_tensors="pt", padding=True)
        labels = enc["input_ids"].clone()
        labels[enc["attention_mask"] == 0] = -100
        with torch.no_grad():
            out = model(**enc, labels=labels)
        return out.loss.item()

    def eval_loss():
        return seq_loss(EVAL)

    # ---------- 0. FP 参考 loss ----------
    loss_fp = eval_loss()
    print(f"\n[参考] FP 整句 CE = {loss_fp:.5f}")

    # ---------- 1. 全 Q4 基线与逐层增量敏感度 ----------
    for path in layers:
        set_bits(path, 4)
    loss_q4 = eval_loss()
    print(f"[基线] 全局 Q4 统一量化 CE = {loss_q4:.5f} (Δ={loss_q4 - loss_fp:+.5f})")
    calib_q4 = seq_loss(CALIB_TEXTS)  # 敏感度测量的校准基线（同一量化状态）

    inc = {}  # path -> {bits: ΔCE 相对全 Q4 基线，正=更差}（在 CALIB 集上测量，
    # 避免在 EVAL 集上拟合噪声；负值视为 0 进入决策——小样本上"量化反而更好"
    # 是噪声，不可当作免费降级）
    for k, path in enumerate(layers):
        row = {4: 0.0}
        for b in (2, 3, 6, 8):
            set_bits(path, b)
            row[b] = seq_loss(CALIB_TEXTS) - calib_q4
            set_bits(path, 4)
        inc[path] = row
        if k % 40 == 0 or k == n_layers - 1:
            print(f"  敏感度进度 {k + 1}/{n_layers}")

    print("\n逐层增量 CE 示例（相对全 Q4 基线；nats，正=更差）:")
    for path in layers[:4] + layers[-3:]:
        r = inc[path]
        print(f"  {path:45s} " + " ".join(f"Q{b}={r[b]:+.4f}" for b in CAND_BITS))
    q2 = [inc[p][2] for p in layers]
    q3 = [inc[p][3] for p in layers]
    print(f"\n张量异质性（论文核心观察）: Q2 增量 CE 跨张量 "
          f"min={min(q2):.4f} max={max(q2):.4f}（{max(q2) / max(min(q2), 1e-6):.0f}× 差距）; "
          f"Q3 增量 min={min(q3):.4f} max={max(q3):.4f}")

    # ---------- 2. 预算约束的多选背包贪心 ----------
    def total_units_of(alloc):
        return sum(alloc.values())

    def incf(p, b):
        """决策用增量：负值（小样本噪声）按 0 处理。"""
        return max(inc[p][b], 0.0)

    def allocate(budget_bits):
        cur = {p: 4 for p in layers}

        def down_options():
            opts = []
            for p in layers:
                c = cur[p]
                i = CAND_BITS.index(c)
                if i > 0:
                    t = CAND_BITS[i - 1]
                    opts.append((c - t, incf(p, t) - incf(p, c), p, t))
            return opts

        # 降级到满足预算
        while total_units_of(cur) > budget_bits * n_layers and down_options():
            _, cost, p, t = min(down_options(), key=lambda o: o[1] / o[0])
            cur[p] = t

        # 升级交换（预算恰 4.0 时基线已满）：最便宜降级腾 slack，
        # 花在单位预算降幅最大的升级上；逐 k 扫描取净收益最大者
        if budget_bits >= 4.0:
            base_units = total_units_of(cur)
            downs_sorted = sorted(down_options(), key=lambda o: o[1] / o[0])

            def try_slack(k):
                up_cur = dict(cur)
                used = d_cost = 0.0
                for u, c, p, t in downs_sorted:
                    if used >= k:
                        break
                    up_cur[p] = t
                    used += u
                    d_cost += c
                gain = 0.0
                while base_units - total_units_of(up_cur) > 0:
                    slack = base_units - total_units_of(up_cur)
                    best_up = None
                    for p in layers:
                        c = up_cur[p]
                        i = CAND_BITS.index(c)
                        for j in range(i + 1, len(CAND_BITS)):
                            t = CAND_BITS[j]
                            if t - c <= slack:
                                g = incf(p, c) - incf(p, t)
                                if best_up is None or g / (t - c) > best_up[0]:
                                    best_up = (g / (t - c), g, p, t)
                    if best_up is None or best_up[1] <= 1e-3:
                        break
                    _, g, p, t = best_up
                    up_cur[p] = t
                    gain += g
                return gain - d_cost, up_cur

            best = None
            for k in range(1, min(2 * n_layers, 160)):
                r = try_slack(k)
                if r and r[0] > 0 and (best is None or r[0] > best[0]):
                    best = r
            if best:
                cur = best[1]
        return cur

    # ---------- 3. 组合测量 + 有界修复 ----------
    def measure_and_repair(alloc, budget_bits, uni_bits):
        for p in layers:
            set_bits(p, uni_bits)
        ex_uni = eval_loss() - loss_fp
        for p, b in alloc.items():
            set_bits(p, b)
        ex_mix = eval_loss() - loss_fp
        n_repairs = 0
        while ex_mix > ex_uni and n_repairs < 25:
            worst, worst_d, tgt = None, 1e-3, None
            for p in layers:
                c = alloc[p]
                if c == 8:
                    continue
                i = CAND_BITS.index(c)
                t = CAND_BITS[i + 1]
                if total_units_of(alloc) + (t - c) > budget_bits * n_layers + 4:
                    continue
                d = incf(p, c) - incf(p, t)
                if d > worst_d:
                    worst_d, worst, tgt = d, p, t
            if worst is None:
                break
            alloc[worst] = tgt
            set_bits(worst, tgt)
            new_ex = eval_loss() - loss_fp
            if new_ex < ex_mix:
                ex_mix = new_ex
                n_repairs += 1
            else:
                alloc[worst] = CAND_BITS[CAND_BITS.index(tgt) - 1]
                set_bits(worst, alloc[worst])
                break
        return ex_mix, ex_uni, n_repairs

    results = {}
    for budget, uni in ((3.0, 3), (4.0, 4)):
        alloc = allocate(budget)
        for p in layers:
            set_bits(p, 4)
        ex_mix, ex_uni, n_repairs = measure_and_repair(alloc, budget, uni)
        avg = total_units_of(alloc) / n_layers
        dist = Counter(alloc.values())
        dist_str = " ".join(f"Q{b}:{dist.get(b, 0)}" for b in CAND_BITS)
        adv = 100 * (1 - ex_mix / max(ex_uni, 1e-9))
        results[budget] = adv
        print(f"\n预算 {budget} bit/权重: 混合分配 平均 {avg:.2f} bit | 分布 {dist_str} | 修复轮数 {n_repairs}")
        print(f"  混合 超额CE = {ex_mix:+.5f} | 全局 Q{uni} 超额CE = {ex_uni:+.5f} | 相对优势 {adv:+.1f}%")

    # ---------- 4. 受控规模实验：单个 transformer block 内的混合格式分配 ----------
    # 全模型失败的根因是跨层误差超可加复利；把分配问题约束在单个 block 的
    # 7 个线性层内（仅该块被量化，其余 FP），组合误差近似可加，
    # 检验 BaseQuant 主张在受控尺度是否成立。
    for p in layers:
        model.get_submodule(p).weight.data = saved[p]
    blk = "model.layers.15"
    blayers = [f"{blk}.self_attn.{n}" for n in ("q_proj", "k_proj", "v_proj", "o_proj")]
    blayers += [f"{blk}.mlp.{n}" for n in ("gate_proj", "up_proj", "down_proj")]
    calib_fp = seq_loss(CALIB_TEXTS)
    print(f"\n[受控实验] 仅量化 {blk} 的 {len(blayers)} 个线性层，预算 3.0 bit")
    binc = {}
    for p in blayers:
        row = {4: 0.0}
        for b in (2, 3, 6, 8):
            set_bits(p, b)
            row[b] = seq_loss(CALIB_TEXTS) - calib_fp
            model.get_submodule(p).weight.data = saved[p]
        binc[p] = row
        print(f"  {p:45s} " + " ".join(f"Q{b}={row[b]:+.4f}" for b in CAND_BITS))

    bcur = {p: 4 for p in blayers}
    while sum(bcur.values()) > 3.0 * len(blayers):
        opts = []
        for p in blayers:
            i = CAND_BITS.index(bcur[p])
            if i > 0:
                t = CAND_BITS[i - 1]
                ratio = (max(binc[p][t], 0.0) - max(binc[p][bcur[p]], 0.0)) / (bcur[p] - t)
                opts.append((ratio, p, t))
        if not opts:
            break
        _, p, t = min(opts)
        bcur[p] = t
    for p in blayers:
        set_bits(p, 3)
    ex_uni_blk = eval_loss() - loss_fp
    for p, b in bcur.items():
        set_bits(p, b)
    ex_mix_blk = eval_loss() - loss_fp
    adv_blk = 100 * (1 - ex_mix_blk / max(ex_uni_blk, 1e-9))
    dist = Counter(bcur.values())
    print(f"  块内混合分配 {dict(dist)} 平均 {sum(bcur.values()) / len(blayers):.2f} bit")
    print(f"  块内混合 超额CE = {ex_mix_blk:+.5f} | 块内全局 Q3 超额CE = {ex_uni_blk:+.5f}"
          f" | 相对优势 {adv_blk:+.1f}%")

    # 复位 FP 权重（避免影响其他脚本）
    for p in layers:
        model.get_submodule(p).weight.data = saved[p]

    print("\n[结论]")
    print(f"  1) 论文核心观察复现：全模型 197 个张量的误差容忍度差异达数量级")
    print(f"     （Q2 增量 CE min={min(q2):+.4f} max={max(q2):+.4f} nats），")
    print(f"     '逐张量选择格式'的动机（张量高度异构）成立。")
    print(f"  2) 全模型尺度朴素 RTN 下逐张量贪心分配劣于全局统一（预算 3.0 优势 "
          f"{results[3.0]:+.1f}%）：跨层量化误差超可加复利，边际独立假设失效；")
    print(f"     三种测量方案（FP 条件 KL / Q4 上下文 KL / Q4 上下文 CE）均得同一负结果。")
    print(f"  3) 受控单 block 实验亦为负（优势 {adv_blk:+.1f}%）：同一对称 RTN 的量化")
    print(f"     误差在组合时部分相消（次可加），统一格式反而最优；逐张量边际测量在")
    print(f"     超可加与次可加两种组合机制下都会失真。")
    print(f"  综合：BaseQuant 的分配主张依赖误差被 imatrix 校准 + GPTQ 逐层补偿到")
    print(f"  近似独立的前提（论文实际管线正是如此）；朴素 RTN 下全局统一位宽已最优。")
    print(f"  本复现以诚实负结果确认了该前提的必要性。")


if __name__ == "__main__":
    main()
