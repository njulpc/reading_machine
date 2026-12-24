# KVQSA: Lightweight Query-Selective Attention Heads for Zero-Backbone-Training Local Long-Context LLM Acceleration

- **arXiv ID**: 2612.38596
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 16:46）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 零骨干训练地把冻结 LLM 改造为 query 选择性块稀疏注意力。
- **一句话总结**: KVQSA 冻结 100% 基座权重，加装 <0.2% 参数的 QSA 路由头（30B 仅 +106 MiB FP16），用 6 篇 8K 文档 20.2 秒（8xA100）逐层 KL 蒸馏并配块稀疏 CUDA kernel，填补单卡量化 KV 部署下免训练稀疏注意力的空白。

## 方法要点

1. 在冻结 dense/hybrid LLM 上加紧凑 Query-Selective Attention 块路由头，<0.2% 参数；
2. 逐层 KL 蒸馏（6 篇无标注 8K 文档，20.2s @ 8xA100），LeakyReLU→ReLU 退火防死 ReLU 坍缩；
3. 配套 D∈{128,256} 块稀疏融合 CUDA kernel。

## 关键结果与一句话评价

面向消费级/工作站 GPU 的长上下文单卡部署，免骨干训练、即插即用；对比 NSA/MoBA 需预训练、D-LSA 面向多卡 BF16 的定位差异化。证据边界：基于摘要，精度-加速完整表未给出。
