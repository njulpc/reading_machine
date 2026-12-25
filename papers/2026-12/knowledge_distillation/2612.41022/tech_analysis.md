# Self Decision Distillation: From Token Prediction to Jev-Like Typed Decision Making

- **arXiv ID**: 2612.41022
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 22:09）
- **主分类**: Artificial Intelligence (cs.AI)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 自决策蒸馏：把预训练 LLM 适配为单次前向的 Jev 类型化决策模型（LLM2Jev）。
- **一句话总结**: TypeSafe 的 System-1 模型 Jev 以远低于前沿 LLM 的成本与延迟匹配其 System-1 决策能力；本文研究 LLM2Jev——把预训练 LLM 在标注任务上适配为单次前向的类型化决策模型。

## 方法要点

1. 目标：LLM → 单次前向 Jev 模型的知识转移；
2. 方法：自决策蒸馏（从 token 预测到类型化决策）；
3. 动机：System-1 决策的低延迟低成本部署。

## 关键结果与一句话评价

基于摘要：LLM2Jev 适配流程有效。一句话评价：蒸馏被用于"推理形态转换"（生成→判别式决策），是蒸馏目标创新的一个方向。
