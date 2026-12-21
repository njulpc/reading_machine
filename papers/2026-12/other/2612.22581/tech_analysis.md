# Keep the Recent, Tier the Past: Bounded KV Memory for Streaming Video with Hybrid VLMs (Varve)

- **arXiv ID**: 2612.22581
- **提交日期**: 2026-12-15（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 流式视频有界 KV 记忆的年龄分层保留：先按年龄段分配历史内存再按重要性选 token。
- **一句话总结**: Varve：先分年龄段再选 token，免训练、query-independent，18.3× 压缩保住 90% 全 KV 精度。

## 方法要点

1. 分析 Qwen3.5 混合架构（Gated DeltaNet + full-attention）：即使随机保留老 KV 条目也改善问答，说明循环状态之外的历史条目有独立价值；但现有重要性分数各有保留偏置，单池竞争中评分偏好直接塑造保留内容。
2. Varve：先把历史内存按年龄段（age ranges）分配，再在各年龄段内按重要性选 token。
3. 免训练、查询无关（query-independent），适合无限流式输入的有界记忆。

## 关键结果与一句话评价

同内存预算下 Qwen3.5-9B 在 7 个基准上对 6 个 KV 压缩基线排名前二（Video-MME 67.1%，MLVU 69.9% M-Avg）；18.3× 压缩在 DelayRecall 上保持 90% 全 KV 精度（CG-Bench 开发子集 8.2×）。

一句话评价：Varve：先分年龄段再选 token，免训练、query-independent，18.3× 压缩保住 90% 全 KV 精度。
