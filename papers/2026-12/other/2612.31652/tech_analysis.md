# CertK: Distributed Certified Indexing for Sharded Sparse Attention in Long-Context Language Models

- **arXiv ID**: 2612.31652
- **提交日期**: 2026-12-19（v1，abs 页 Submission history）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 分片稀疏注意力的分布式认证索引：每 GPU 几个分数给出全局第 k 高分紧下界，省掉跨 GPU 候选收集。
- **一句话总结**: CertK：下界认证让分片稀疏注意力免全量候选收集，128 GPU 流量降 39.3×。

## 方法要点

1. 稠密注意力下每 token 成本随 prompt 增长；稀疏注意力每 query 取 top-k key，但 KV 分片到多 GPU 时任一 GPU 可能持有全部 top-k，vLLM 需从每个 GPU 收集 k 个候选，通信随 GPU 数线性增长。
2. 核心论点：每个 GPU 的少数分数可给出全局第 k 高分的紧下界，低于该界的候选可直接省略；CertK 将该思想用于本地筛选与分布式选择，并证明分布式选择保持被筛选候选中的精确 top-k。
3. 在 vLLM 中以融合 Triton 内核实现。

## 关键结果与一句话评价

744B GLM-5.1 与 671B DeepSeek-V3.2、两个 HPC 平台（Chameleon TACC、NCSA DeltaAI）：Chameleon 单张 H100 上 1M-token prompt 比 GLM-5.1 原始索引器快 1.90×；DeepSeek-V3.2 上 8 个基线 3 数据集质量对比持平 DSA；4 节点 16 GH200 上 1M-token prefill 步提速 1.30×、TTFT 1.26×；128 GH200 大规模下每 GPU 流量降 39.3×、选 key 快 4.29×。

一句话评价：CertK：下界认证让分片稀疏注意力免全量候选收集，128 GPU 流量降 39.3×。
