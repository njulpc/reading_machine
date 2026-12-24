# TES-Attn: Sparse Attention via Spatial Tessellation and Moment Matching

- **arXiv ID**: 2612.39026
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 20:49）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: DiT 免训练稀疏注意力的空间镶嵌与 K-V 矩匹配。
- **一句话总结**: TES-Attn 用空间镶嵌把 query/key 组织成组与单元做低成本全局候选检索+细粒度选择，对被丢弃 token 用联合 K-V 矩匹配构造一对捕获键值变化的节点，恢复 query 依赖响应，免训练。

## 方法要点

1. 空间镶嵌：query/key 组织为局部组与单元，先低成本全局检索再细粒度选择；
2. 联合 K-V 矩匹配：每单元构造两个配对节点捕获键变化及关联值变化；
3. 恢复被跳过 token 的非线性、query 依赖响应，免训练。

## 关键结果与一句话评价

面向 3D/视频生成 DiT 的长序列注意力加速；摘要未给出数值。证据边界：基于摘要。
