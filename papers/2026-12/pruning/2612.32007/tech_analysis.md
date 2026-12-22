# Progressive Spatial-to-Semantic Visual Token Pruning for Efficient VLM Inference

- **arXiv ID**: 2612.32007
- **提交日期**: 2026-12-19（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: VLM 视觉 token 的两阶段渐进剪枝：编码器前"空间到语义"岭回归打分 + 门控吸收 + 解码器层问题条件精修。
- **一句话总结**: Ps²P：answer-loss 梯度训练的打分器让视觉 token 从"空间分布"渐进到"问题语义"，88.9% 剪除仍留 95.8% 性能。

## 方法要点

1. 用稠密模型 answer-loss 梯度训练的 ridge scorer，仅凭图像特征即可识别对答案敏感的 patch；同一图像不同问题的 patch 敏感度不同，精修候选集更有利。
2. 解码器前：ridge scorer 选出空间分布的 patch，相似邻居经门控合并（gated merging）被吸收。
3. 中间解码器层：text-to-visual 注意力按具体问题选出问题专属子集。

## 关键结果与一句话评价

LLaVA-1.5-7B 上 FLOPs 降 70.6%、prefill KV cache 存储降 73.5%；平均每层视觉 token 比稠密少 88.9% 的同时，7 个基准平均保留 95.8% 稠密性能，为所比较方法中最佳。

一句话评价：Ps²P：answer-loss 梯度训练的打分器让视觉 token 从"空间分布"渐进到"问题语义"，88.9% 剪除仍留 95.8% 性能。
