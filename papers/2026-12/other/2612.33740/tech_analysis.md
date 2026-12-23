# SPADE: Sparse Attention for Video Diffusion Transformers Without the Knee

- **arXiv ID**: 2612.33740
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 视频 DiT 免训练块稀疏 attention 的去膝折设计：均匀逐行预算 + query 锚定摘要近似被跳过块。
- **一句话总结**: SPADE：先解释清楚"为什么会突然崩"，再用最简设计把膝折消掉——免训练稀疏 attention 的范本。

## 方法要点

1. 诊断：高稀疏块稀疏方法共享约 94% 稀疏度处的"膝折"——行内几乎没有精确计算的 key 块 + 被跳过块被直接丢弃。
2. SPADE：每个被跳过块用 query 锚定摘要近似；均匀逐行预算保证每行有最小计算量；摘要同时改进其它给每行最小预算的选择法。
3. 可选认证：从少量采样 query 的精确 attention 认证每次 attention 调用，不合格者提升预算。

## 关键结果与一句话评价

VBench × 80%-99% 十二档稀疏：LPIPS 较基线最多 −71%、较均匀预算最多 −19%；97% 稀疏下零视频破裂（基线 69-79% 破裂）；CUDA kernel 较稠密 attention 27×、较基线参考 kernel 同稀疏度 2.1×。

一句话评价：SPADE：先解释清楚"为什么会突然崩"，再用最简设计把膝折消掉——免训练稀疏 attention 的范本。
