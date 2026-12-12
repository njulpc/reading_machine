# SparseHBF: Efficient KV Management for Native Sparse Attention on High-Bandwidth Flash

- **arXiv ID**: 2612.15728
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.AR
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 高带宽闪存（HBF）上原生稀疏注意力模型的 KV 管理。
- **一句话总结**: SparseHBF：让原生稀疏注意力在 HBF 上可部署的三板斧——少写、均摊、预取。

## 方法要点

1. Prefill 引导的选择性 KV 写：按 prefill 选择统计只写高频被选 KV，缓解写阻塞。
2. 请求感知 indexer striping：每请求独占 stripe 使索引键均匀分布、并行读取。
3. 机会主义层先行 KV 预取：利用跨层/跨步选择局部性，用空闲读槽预取后续层可能选的 KV。

## 关键结果与一句话评价

四个生产模型的 trace 驱动仿真：平均比 HBFlex 高 2.06×、最高 25.2×；比 H3/FlashAccel/SPLASH 平均高 2.36–7.13×。

一句话评价：SparseHBF：让原生稀疏注意力在 HBF 上可部署的三板斧——少写、均摊、预取。
