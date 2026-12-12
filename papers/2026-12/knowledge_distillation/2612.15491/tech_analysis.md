# Let's Fail Step by Step: Better Contrastive Distillation with Reliable Worse Teachers

- **arXiv ID**: 2612.15491
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.LG
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 用负向 steering 构造"更差教师"的对比蒸馏
- **一句话总结**: 以自然语言负向 steering 构造"更差教师"，免任务 RL 即可扩展对比蒸馏，负向一致优于正向。

## 方法要点

1. 对比蒸馏新范式：强教师 vs 其自身负向 steered 版本，无需任务特定 RL 训练的教师对。
2. 用自然语言描述鼓励不良行为（如错误/不严谨推理）来构造负向教师，对比奖励简单且可解释。

## 关键结果与一句话评价

数学推理任务上，把负向教师 steered 向错误推理显著提升奖励训练效果，且一致优于正向 steering（用特权信息引导）。

一句话评价：以自然语言负向 steering 构造"更差教师"，免任务 RL 即可扩展对比蒸馏，负向一致优于正向。
