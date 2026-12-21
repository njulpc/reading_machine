# Does Better Rationale Generation Improve Classification? Context-Aware Fusion and Dual-Head Reasoning Distillation for Small Language Models

- **arXiv ID**: 2612.21229
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 电商相关性分类小模型的数值融合 + 双头推理蒸馏（判别头 + 教师理由监督）。
- **一句话总结**: 理由一致性≠决策效用：生成式监督应按下游任务效用而非理由一致性评估，本框架初步结果显示两者会脱钩。

## 方法要点

1. 轻量 MLP 把候选集数值统计与语言模型末层表征融合，避免把数值特征文本序列化。
2. 双头：判别头直接预测相关性；训练时原 LM 头接受结构化教师理由监督（rationale supervision）。
3. 进一步用拒绝采样与 GRPO 做因子级（factor-level）理由优化，并考察理由一致性与分类决策效用的关系。

## 关键结果与一句话评价

在 query-disjoint 的公开 ESCI 二分类改造集上：数值融合使 ROC-AUC 从约 0.69 提升到约 0.70，联合理由监督再增约 35 个基点；GRPO 使教师因子一致性提升约 100 个基点，但分类 ROC-AUC 与 macro-F1 无可见改善；推理端保留判别式直推、无需自回归理由解码。

一句话评价：理由一致性≠决策效用：生成式监督应按下游任务效用而非理由一致性评估，本框架初步结果显示两者会脱钩。
