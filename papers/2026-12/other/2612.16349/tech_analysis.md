# Frame Attention: Frame-Aware Sparse Attention for Efficient Video Diffusion

- **arXiv ID**: 2612.16349
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 视频扩散的帧感知稀疏注意力：区域模板重构 + 路由块精确计算。
- **一句话总结**: Frame Attention：把空间注意力的"帧内规律性"变成免费午餐，10% 精确注意拿最高 VBench。

## 方法要点

1. 把注意力视为区域输出混合，将"区域收到多少注意力"与"区域内如何分布"解耦；视频模型后者高度规则。
2. 每头模板离线校准，条件 KL 比均匀模板降低 66.3%。
3. 对路由块算精确注意力，其余块用校准模板按池化 Q/K 估计的注意力质量加权重构。

## 关键结果与一句话评价

Wan2.1-1.3B、LTX-Video 及 33B MiniMax-H3 上约 10% 精确注意力即最接近稠密结果、VBench 总分在稀疏方法中最高；比 FlashAttention 快 5.3×、端到端 1.7×。

一句话评价：Frame Attention：把空间注意力的"帧内规律性"变成免费午餐，10% 精确注意拿最高 VBench。
