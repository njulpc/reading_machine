# Astra-Attn: Adaptive Sparsity Through Routing and Allocation for Video Diffusion Transformers

- **arXiv ID**: 2612.40216
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 10:54）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 视频 DiT 的自适应稀疏注意力：相同比例精确块在不同头、不同请求间误差差异大，按头/请求路由分配稀疏预算。
- **一句话总结**: 视频扩散的稀疏注意力对选定块精确计算、其余近似；Astra-Attn 观察到同样稀疏率下误差跨头跨请求差异巨大，提出按头与请求自适应路由稀疏预算（Astra-Attn）。

## 方法要点

1. 观察：相同稀疏率下不同头/请求的误差差异大；
2. 方法：稀疏预算的头级路由与分配；
3. 面向视频扩散 Transformer 加速。

## 关键结果与一句话评价

基于摘要：自适应分配优于固定稀疏率；数值需查全文。一句话评价：稀疏注意力预算分配的自适应化，呼应 KVSteer 的"配置依赖"观察。
