# QUASAR: Query-Adaptive Sparse Attention with Recovery for Video Generation

- **arXiv ID**: 2612.14231
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 视频生成的查询自适应稀疏注意力+未选块贡献恢复
- **一句话总结**: QUASAR：块选择+贡献恢复的稀疏注意力，85% 稀疏下 1.54× 端到端加速。

## 方法要点

1. 块相关度分数选择 KV 块做精确计算：Full-Domain 变体对全部合法 KV 块打分，Candidate-Constrained 变体在外部稀疏方法给的候选集内打分。
2. 恢复机制：默认用未选块的 key/value 统计摘要估计其贡献，与精确注意力在同一归一化下合并（另有 Rec+ 变体）。

## 关键结果与一句话评价

85% 稀疏下端到端加速 1.54×。

一句话评价：QUASAR：块选择+贡献恢复的稀疏注意力，85% 稀疏下 1.54× 端到端加速。
