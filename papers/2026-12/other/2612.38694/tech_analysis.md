# Linear Indexer: Understanding and Accelerating DeepSeek Sparse Attention

- **arXiv ID**: 2612.38694
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 17:29）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 加速 DeepSeek Lightning Indexer 的免训练线性化。
- **一句话总结**: 发现去掉头维 ReLU 后检索基本不受影响，可把 64 个加权 query 头在全局扫描前精确折叠为一个；256K 上下文中 Indexer 占 prefill GPU 忙时 33.3%，线性得分选 key、原打分器重排扩大候选提召回。

## 方法要点

1. 剖析 Lightning Indexer 的逐 key 二次打分成本（256K 下 33.3% prefill GPU 忙时）；
2. ReLU 去除后折叠 64 加权 query 头为一个线性打分；
3. 原打分器对扩大候选重排以保召回，免训练。

## 关键结果与一句话评价

保持对齐全扫描性能的同时降低索引成本；摘要未给出总加速比。证据边界：基于摘要。
