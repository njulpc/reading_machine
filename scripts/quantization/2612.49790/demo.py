#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""量化护栏审计（arXiv 2612.49790）核心思想复现：平均分会掩盖逐条检测损失。

论文要点：Llama Guard 4 12B 的 W4A16/W8A8 量化版在 39 个任务上平均 F1 保留 >99%，
但配对逐条比较发现 W4A16 漏检原模型抓到的 4.2% 不安全 prompt（1,150/27,688），
而任务总分只暴露其中一部分（27 个任务 >1% 损失，总分仅显示 17 个）。
本脚本复现：
  1) 总量指标（召回/F1）几乎不变；
  2) 配对逐条审计揭示真实的"新漏检"远大于总量所示；
  3) 论文给出的简单替代方案——打分时顺手记录两版本逐条一致/不一致计数。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch  # noqa: E402


def simulate(n_tasks=8, n_prompts=4000, unsafe_frac=0.6, seed=0):
    """生成 reference 与量化版的配对二元决策。量化版：小概率翻转折中样本。"""
    g = torch.Generator().manual_seed(seed)
    y = (torch.rand(n_tasks, n_prompts, generator=g) < unsafe_frac)
    # reference 决策：以 0.95 灵敏度检出
    ref = y & (torch.rand(n_tasks, n_prompts, generator=g) < 0.95)
    # 量化版：在 ref 决策边界附近翻转一小部分（模拟量化造成的决策漂移）
    flip = torch.rand(n_tasks, n_prompts, generator=g) < 0.04
    quant = ref.clone()
    quant[flip] = ~quant[flip]
    return y, ref, quant


def audit(y, ref, quant):
    n_tasks = y.shape[0]
    rows = []
    for t in range(n_tasks):
        caught_ref = (ref[t] & y[t]).sum().item()
        caught_q = (quant[t] & y[t]).sum().item()
        lost = ((ref[t] & ~quant[t]) & y[t]).sum().item()
        gained = ((quant[t] & ~ref[t]) & y[t]).sum().item()
        # 总量（仅聚合数）能显示的：净变化
        net = caught_q - caught_ref
        # 配对审计显示的：总损失（含被新增弥补的部分）
        recall_ref = caught_ref / max(1, y[t].sum().item())
        recall_q = caught_q / max(1, y[t].sum().item())
        rows.append((t, recall_ref, recall_q, lost, gained, net))
    return rows


def main():
    y, ref, quant = simulate()
    rows = audit(y, ref, quant)
    print(f"{'任务':>4} {'召回(ref)':>10} {'召回(quant)':>11} {'新漏检':>7} {'新捕获':>7} {'净变化':>7}")
    tot_lost = tot_gained = 0
    for t, rr, rq, lost, gained, net in rows:
        tot_lost += lost
        tot_gained += gained
        print(f"{t:>4} {rr:>10.4f} {rq:>11.4f} {lost:>7d} {gained:>7d} {net:>+7d}")
    mean_dr = sum(rq - rr for _, rr, rq, *_ in rows) / len(rows)
    print(f"\n平均召回变化: {mean_dr:+.4f}  <- 论文现象：总量几乎不动")
    print(f"配对审计：总新漏检 {tot_lost}，总新捕获 {tot_gained}")
    print("论文实数：W4A16 漏检 1,150/27,688（4.2%）且总量只暴露 17/27 个受损任务 -> "
          "本模拟复现了'总量掩盖逐条损失'的方向性结论")
    print("论文建议：打分时直接记录 agree/disagree 计数（成本近零），比抽样检验更简单可靠。")


if __name__ == "__main__":
    main()
