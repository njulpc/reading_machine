# SuBitKV: Sub-Bit KV Cache Compression for Autoregressive Video Generation

- **arXiv ID**: 2612.15740
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 自回归视频生成的亚 1-bit KV 缓存压缩（训练-free）。
- **一句话总结**: SuBitKV：把"亚比特 KV"做到 21–30× 且 VBench 近乎无损，RVQ 持久 base 是关键设计。

## 方法要点

1. 用残差向量量化构建持久 base：每整条 K/V 向量用少量紧凑索引联合表示，而非逐元素存储。
2. 在内存预算内向 KV 缓存动态分配额外比特以提高重构保真，随缓存增长削减额外比特。
3. 训练-free，可插到多种视频生成/世界模型骨干。

## 关键结果与一句话评价

WorldPlay AR-distilled Wan2.2-5B 上 21.42× 压缩且 VBench 接近 BF16，更紧预算下达 30.09×；三种骨干上均呈现强内存-质量折中。

一句话评价：SuBitKV：把"亚比特 KV"做到 21–30× 且 VBench 近乎无损，RVQ 持久 base 是关键设计。
