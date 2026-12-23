# GroupIndex: Accelerating Sparse Attention via Learned Cross-Query Indexing

- **arXiv ID**: 2612.37542
- **提交日期**: 2026-12-23（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 跨 query 共享稀疏索引扫描：共享扫描必须保留任一成员选中的 key——训练替代索引器恢复并集。
- **一句话总结**: GroupIndex："并集而非平均"的洞察 + 轻量代理索引器，让 DSA 类稀疏 attention 的索引开销可扩展。

## 方法要点

1. 指出平均 query 是错的：共享扫描必须保留任一组成员选中的每个 key，应取跨 query 的最大相关度而非平均。
2. Surrogate Indexer：离线在缓存的激活与选择标签上训练，恢复原生索引器 per-query 选择的并集；联合学习逐头 query 聚合与打分投影。
3. 硬件感知过程逐层选组宽与候选预算；推理时代理每 group 只扫一次前缀出共享候选集，原生索引器在候选集上做每 query 终选。

## 关键结果与一句话评价

DeepSeek-V4-Flash × 64K-1M：LongBench-v2/LongMemEval/RULER 精度匹配全扫描；1M token 索引器加速 15.7×、端到端 prefill 1.92×。

一句话评价：GroupIndex："并集而非平均"的洞察 + 轻量代理索引器，让 DSA 类稀疏 attention 的索引开销可扩展。
