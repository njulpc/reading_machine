# Event-ReHead: Event-Aware Head Retrieval and Memory-Augmented Streaming Video Understanding

- **arXiv ID**: 2612.38729
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 17:49）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 事件语义化的流式视频 KV 缓存检索。
- **一句话总结**: Event-ReHead 把帧级检索证据重组为事件骨架紧凑表示，并按 query 选择注意力头，免训练改善流式视频理解的连续证据检索。

## 方法要点

1. 把视频记忆从独立视觉 token 组织为事件骨架，保留时间语义；
2. query 特定注意力头选择策略；
3. 免训练，保持帧级检索效率。

## 关键结果与一句话评价

面向流式视频 QA 的内存/延迟约束；摘要未给出数值。证据边界：基于摘要。
