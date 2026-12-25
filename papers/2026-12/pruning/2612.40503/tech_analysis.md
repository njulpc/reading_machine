# PlanePruner: Plane-Guided Visual Token Compression for 3D Spatial Reasoning

- **arXiv ID**: 2612.40503
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 15:40）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（pruning）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 3D 空间推理的 VLM 视觉 token 压缩：多视角观测产生长视觉序列，用平面引导压缩。
- **一句话总结**: 多视角 3D 场景输入产生长视觉 token 序列，PlanePruner 用几何平面先验引导视觉 token 压缩以保住空间推理能力。

## 方法要点

1. 动机：3D 空间推理的多视角编码产生超长视觉序列；
2. 平面引导：利用场景几何结构（平面）做 token 选择与压缩；
3. 面向 VLM 三维理解的效率优化。

## 关键结果与一句话评价

基于摘要：在 3D 空间推理任务上报告压缩-精度权衡；数值需查全文。一句话评价：几何先验引导 token 压缩，贴合 3D 任务的结构性设计。
