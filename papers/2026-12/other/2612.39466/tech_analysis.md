# Before the Question Arrives: Causal Evidence Budgeting for Streaming Video Understanding

- **arXiv ID**: 2612.39466
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 00:32）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 流式视频理解的因果证据预算分配。
- **一句话总结**: StreamingReTAKE 把视觉 token 容量指向信息帧构建紧凑证据池，更多帧到达后联合选择共享证据，将"保留什么"的决定从帧到达时刻推迟到证据更完整时，免训练。

## 方法要点

1. 因果证据预算：视觉 token 与 KV 容量随时间分配；
2. 紧凑证据池 + 事后联合选择，推迟保留决策；
3. 免训练框架。

## 关键结果与一句话评价

针对流式视频理解中"问题未到先丢证据"的错配；摘要未给出数值。证据边界：基于摘要。
