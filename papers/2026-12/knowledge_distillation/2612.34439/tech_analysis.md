# SelfSCRIBE: Self-Distillation Policy Optimization from Verified Teacher Rollouts

- **arXiv ID**: 2612.34439
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 自蒸馏策略优化中让教师"写答案"：可验证教师 rollout + 难度自适应分配，治 SDPO 的风格漂移。
- **一句话总结**: SelfSCRIBE："教师写+可验证"替代"教师打分"，代码生成自蒸馏的漂移问题被显著抑制。

## 方法要点

1. 诊断：SDPO 特权上下文诱导教师产生特权答案风格，学生复制后带到无关任务，构成 SDPO 遗忘的主因之一。
2. SelfSCRIBE：教师直接写回答（而非只打分），每个教师样本可验证；沿教师 token 蒸馏学生。
3. 难度自适应 rollout 分配偏向未解题，抑制漂移、减少遗忘。

## 关键结果与一句话评价

LiveCodeBench v6：Qwen3-8B 55.0 vs SDPO 51.5，Qwen3-1.7B 41.5 vs 35.4；SDPO 在 8B 掉 10 个 IFEval 点而 SelfSCRIBE 几乎不掉；代码已开源。

一句话评价：SelfSCRIBE："教师写+可验证"替代"教师打分"，代码生成自蒸馏的漂移问题被显著抑制。
