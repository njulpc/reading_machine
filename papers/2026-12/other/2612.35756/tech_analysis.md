# DemandKV: Learned Sparse Attention with Tiered KV Caching for LLM Serving

- **arXiv ID**: 2612.35756
- **提交日期**: 2026-12-22（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 冻结权重的学习稀疏 attention + 分层 KV 服务：全量历史存主机 DRAM，GPU 只留 68 B/token 路由索引。
- **一句话总结**: DemandKV："学习路由索引 + 主机分层缓存"让稀疏 attention 在服务层面真正可用。

## 方法要点

1. 路由器在冻结权重上学习：token 语义与相对位置解耦、敏感层分配更大预算、运行值均值恢复未选背景 token——免微调保全精度。
2. 分层存储：完整 KV 历史在主机 DRAM，GPU HBM 只存每 token 每 KV 头 68 B 路由索引（BF16 KV 的 6.6%-13.3%）；相邻解码步高度复用活跃 token，小 HBM 热缓存覆盖多数读，未命中页与计算并行从主机取。
3. 服务机制：原地复用已有主机前缀，避免批量 HBM 重载。

## 关键结果与一句话评价

4×H200、27B-109B 混合/MoE/稠密模型 × 五个基准：宏平均精度匹配 Full-KV；SLO 合规请求容量最高 1.81×于纯 HBM 引擎；goodput 较 SGLang-HiCache 高 1.23-3.39×（较 vLLM-Offload 高 4.4-36.4×）。

一句话评价：DemandKV："学习路由索引 + 主机分层缓存"让稀疏 attention 在服务层面真正可用。
