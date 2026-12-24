# Pushing the Capacity-Throughput Frontier of High-bandwidth Flash via Sparse Attention in LLM

- **arXiv ID**: 2612.38637
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 17:06）
- **主分类**: Hardware Architecture (cs.AR)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 面向 HBF 服务的稀疏注意力吞吐配置。
- **一句话总结**: 把真实请求的 plane-load 统计纳入 HBF 解码吞吐建模，给出聚类化稀疏注意力配置；100ms TPOT SLO、16 GPU 下 Llama 3.1 405B 长上下文吞吐 +3.33×、Llama 4 Maverick +2.61×。

## 方法要点

1. 量化 plane-load 不均衡对 batched serving 稀疏注意力收益的影响；
2. 真实请求 plane-load 统计驱动的解码吞吐模型；
3. 面向 HBF 架构的聚类化稀疏注意力配置。

## 关键结果与一句话评价

Llama 3.1 405B +3.33×、Llama 4 Maverick +2.61×（1/4μs HBF 页读延迟平均）。证据边界：基于摘要。
