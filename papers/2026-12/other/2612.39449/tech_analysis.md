# BatonKV: Full-FOV Visual KV Group Selection for Unseen Multi-Turn Queries in Vision-Language Models

- **arXiv ID**: 2612.39449
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 00:23）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: VLM 视觉 KV 沿 GQA 头维的离线分组选择。
- **一句话总结**: BatonKV 用静态二值掩码在选中 GQA 组保留全部视觉位置、其余组只留 4 个均匀空间锚点，文本 KV 全保、零在线开销；Qwen3-VL-32B 未见追问四任务平均 83.75，几乎对齐 Full KV 的 83.78。

## 方法要点

1. 沿 GQA 头维分配视觉 KV：选中组全保、其余组保 4 个均匀空间锚点；
2. 离线从 24 GUI + 24 文档探针选择分组，用 post-softmax 插值规避 pre-softmax (1-m) 敏感度衰减；
3. 把部署二值化代价分解为连续损失+硬 Top-K 投影误差。

## 关键结果与一句话评价

Qwen3-VL-32B 统一四任务未见追问平均 83.75（一轮主设定）/83.23（两轮参考）对 Full KV 83.78，零在线选择开销。证据边界：基于摘要。
