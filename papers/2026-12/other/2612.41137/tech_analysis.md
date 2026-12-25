# Shared Sparse Semantic IDs for Autoregressive and Parallel Generative Recommendation

- **arXiv ID**: 2612.41137
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 23:37）
- **主分类**: Information Retrieval (cs.IR)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 自回归与并行生成推荐共享的稀疏语义 ID：残差量化多 token 分配相似属性，稀疏共享设计提升 token 效率。
- **一句话总结**: 语义 ID 让生成式推荐跨 item 共享信息；本文设计共享稀疏语义 ID，使每个 token 捕捉其他 token 缺失的信息，同时服务自回归与并行生成两种推荐范式。

## 方法要点

1. 对象：生成式推荐的语义 ID（残差量化 token 化）；
2. 问题：残差量化给相似属性重复分配 token；
3. 方案：共享+稀疏的 SID 设计。

## 关键结果与一句话评价

基于摘要：两类生成范式下均改善；数值需查全文。一句话评价：推荐系统的 token 化效率设计，属表示压缩应用。
