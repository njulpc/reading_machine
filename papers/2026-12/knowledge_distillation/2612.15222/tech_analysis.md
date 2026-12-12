# When a Teacher Contradicts Its Own Rules: Rule-Constrained On-Policy Distillation

- **arXiv ID**: 2612.15222
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.LG
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 规则约束的 on-policy 蒸馏（RC-OPD）
- **一句话总结**: RC-OPD：规则判据修正教师目标，Qwen3-VL 8B→2B 三任务 AUROC 提升 1.56–4.42 分。

## 方法要点

1. 发现困境：规则治理任务中，冻结教师可能对整体决策给高概率、对支撑规则给低分。
2. 用样本级规则判据修正教师的决策目标。
3. 加权 Bernoulli I-projection：在 log-odds 空间保留已满足规则的分数、修复冲突分数。

## 关键结果与一句话评价

Qwen3-VL 8B→2B 蒸馏，Hateful Memes、EVADE、ProcessBench 三任务 AUROC 分别提升 4.42、4.04、1.56 分；学生推理时仅凭任务 prompt 作答。

一句话评价：RC-OPD：规则判据修正教师目标，Qwen3-VL 8B→2B 三任务 AUROC 提升 1.56–4.42 分。
