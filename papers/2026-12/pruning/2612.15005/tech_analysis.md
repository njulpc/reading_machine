# LoopDAS: Delta-Guided Activation Sparsity for Efficient Inference in Looped Language Models

- **arXiv ID**: 2612.15005
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.AI
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 循环式（looped）LLM 的免训练跨步激活稀疏
- **一句话总结**: LoopDAS：循环式 LLM 的免训练增量引导激活稀疏，60% 稀疏下近无损并获 1.23–1.46× 解码加速。

## 方法要点

1. 针对 looped LM 相邻步共享投影权重的特点，提出 Delta 引导的跨循环更新（DCU）选择每步需更新的输入通道子集。
2. 配合跨循环差异校准与旋转（CDCR）机制，进一步利用跨步结构减少冗余计算。

## 关键结果与一句话评价

60% 激活稀疏下零样本精度接近稠密模型，解码加速 1.23–1.46×，且全程免训练。

一句话评价：LoopDAS：循环式 LLM 的免训练增量引导激活稀疏，60% 稀疏下近无损并获 1.23–1.46× 解码加速。
