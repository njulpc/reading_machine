# Reusing Sparse Attention Routes Across Depth and Position with Hashed Challengers (Baton)

- **arXiv ID**: 2612.21712
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 跨层跨位置复用稀疏注意力路由：符号随机投影草图找回所有"挑战者"块。
- **一句话总结**: Baton：路由中继 + 哈希挑战者，11% 打分保住 99.998% 一致，128K 下 TTFT −12%。

## 方法要点

1. 从上一层与前一个 query block 中继路由，避免每步重算完整 query-chunk 分数矩阵。
2. 用符号随机投影草图（范数增广把路由分数变成余弦相似度）+ 精确打分候选集定阈，保证召回所有可能进入 top-k 的挑战者 chunk。
3. 证明新路由以 ≥1−k·e^(−2Bt²) 概率等于全路由（B 为草图位数、t 为间隔）。

## 关键结果与一句话评价

Qwen2.5-7B + DHSA 路由 128K：99.998% 单元与全路由一致，每中继单元只给 11% chunk 打分；RULER、针检、LongBench 分数不变；路由提速 1.86×、TTFT 降低 12%；32K 及以下草图构建开销超过收益。

一句话评价：Baton：路由中继 + 哈希挑战者，11% 打分保住 99.998% 一致，128K 下 TTFT −12%。
