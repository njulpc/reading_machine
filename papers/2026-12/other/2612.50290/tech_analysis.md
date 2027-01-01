# From Adjacency to Similarity: Mitigating Periodic Weak Spots in Compressed Sparse Attention Indexers

- **arXiv ID**: 2612.50290
- **v1 提交日期**: 2026-12-31（cs.CV）
- **分析级别**: 基础分析（other，稀疏注意力索引压缩）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 稀疏注意力索引器中"相邻 key 压缩为单索引 key"引入的周期性弱点（chunk 边界附近性能系统性下降）。
- **一句话总结**: 论文提出信号稀释假设并推导组内 logit 方差与稀释的双边理论界，据此设计 Spark-Regroup——按 query 感知相似度（嵌套时间+特征空间二分）而非位置相邻分组，256K NIAH 上把连续分块 28.71 个百分点的 best-to-worst 相位差压缩到 0.78。

## 方法要点

1. **理论诊断**：信号稀释假设 + 组内 logit 方差的双边界，解释 chunk 端部性能塌陷。
2. **Spark-Regroup 分组**：嵌套时序与特征空间二分构造等大小组，组可跨原始 chunk 边界。
3. **免训练验证**：training-free 稀疏注意力适配 Qwen3.6-35B-A3B。

## 关键结果与一句话评价

256K token NIAH 中连续基线 best-to-worst 相位差 28.71 pp，Spark-Regroup 仅 0.78。一句话评价：从"位置相邻"转向"语义相似"的分组思路对凡是对 key 做块压缩的稀疏注意力系统都有直接借鉴价值。
