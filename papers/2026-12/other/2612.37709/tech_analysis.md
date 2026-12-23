# FuseSpec: Draft and Verify in Parallel with a Unified Model for Efficient Self-Speculative Decoding

- **arXiv ID**: 2612.37709
- **提交日期**: 2026-12-23（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 统一模型同一次 forward 并行验证+起草：LoRA 自草稿 + 微验证器预测接受长度。
- **一句话总结**: FuseSpec：把"验证"和"下一轮起草"折叠进同一次 forward，自草稿的延迟瓶颈被系统性拆掉。

## 方法要点

1. 冻结目标模型 + LoRA 草稿适配器，同一次 forward 既验证当前提案又起草下一轮。
2. 关键洞察：草稿置信度等已有特征可预测接受长度；轻量微验证器估计 token 级接受概率，指导"选择性下轮起草"的前缀选择。
3. 精确目标验证决定提交哪些 token，保持目标分布不变。

## 关键结果与一句话评价

8B-27B 目标模型 × SPEED-Bench：较 DSpark 平均解码快 30-51%，16K 上下文快 46-79%；额外参数少 34-64%。

一句话评价：FuseSpec：把"验证"和"下一轮起草"折叠进同一次 forward，自草稿的延迟瓶颈被系统性拆掉。
