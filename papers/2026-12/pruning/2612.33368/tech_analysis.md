# Trust-Region On-Policy Sparse Optimization for Pruning Reasoning Language Models

- **arXiv ID**: 2612.33368
- **提交日期**: 2026-12-20（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 推理模型的 on-policy 稀疏优化：KL 信任域约束下的迭代剪枝-复活，缓解校准数据与稀疏模型的分布失配。
- **一句话总结**: SCOUT：on-policy 数据 + KL 信任域掩码更新，让高稀疏度下的推理模型剪枝终于可用。

## 方法要点

1. 指出剪枝推理模型的关键难题：剪枝改变了生成中遇到的 prefix（prompt 与部分生成序列），固定的 off-policy 校准数据与不断演化的稀疏模型越来越失配。
2. SCOUT 核心：通过迭代"剪枝+复活"动态精修稀疏掩码，并把每次掩码更新约束在 KL 散度信任域内以界定策略漂移。
3. 对理想化的交替过程建立 stationarity 界：信任域预算与 rollout 新鲜度共同决定收敛邻域。

## 关键结果与一句话评价

在多个规模的 Qwen3 模型上，SCOUT 在高稀疏度下大幅超越现有剪枝方法，有效抑制推理性能下降。

一句话评价：SCOUT：on-policy 数据 + KL 信任域掩码更新，让高稀疏度下的推理模型剪枝终于可用。
