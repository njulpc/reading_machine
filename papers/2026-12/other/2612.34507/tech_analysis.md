# Exploiting Token-Expert Affinity for Efficient Distributed DLM-MoE Inference

- **arXiv ID**: 2612.34507
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: DLM-MoE 分布式推理的 token-专家亲和度利用：专家爆炸的联合 token-expert 视角。
- **一句话总结**: DLM-MoE：从 token-专家亲和度而非专家中心看调度，分布式扩散 MoE 提速 1.36×。

## 方法要点

1. 扩散语言模型块并行解码 + token 级路由导致专家爆炸：并发 token 激活大比例专家池，分布式部署下计算与跨设备通信大增。
2. 现有方法多为专家中心视角，只调节专家激活，忽视 token 侧路由分布与专家共激活模式中的局部性机会。
3. 提出 token-expert 亲和度刻画（相关专家激活的 token 组 + 被重叠 token 组反复共激活的专家），并构建亲和感知的分布式推理框架协同专家放置、token 分配与运行时适配。

## 关键结果与一句话评价

典型基准上最高 1.36× 加速且精度损失微小。

一句话评价：DLM-MoE：从 token-专家亲和度而非专家中心看调度，分布式扩散 MoE 提速 1.36×。
