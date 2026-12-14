# TAME: Training-Free Approximate Multiplier Error Compensation for Transformer Accelerators

- **arXiv ID**: 2612.18973
- **提交日期**: 2026-12-12（v1，abs 页 Submission history）
- **主分类**: cs.AR
- **分析日期**: 2026-12-15
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 近似乘法器（AxM）在 Transformer 加速器上的免训练误差补偿。
- **一句话总结**: TAME：给每个近似 GEMM 配 scale/bias 的"免重训练补丁"，让整数 AxM 在 7B LLM 上从不可能变成 1.4 小时校准。

## 方法要点

1. 近似乘法器可降功耗与延迟，但其误差在 Transformer 逐层累积、严重掉点；现有 ViT 方案靠 AxM 感知重训练，LLM 重训练代价过高。
2. TAME 为每个近似 GEMM 引入一组 scale 与 bias 参数，使其输出逼近精确 GEMM 输出；参数由小校准集经正则闭式回归拟合，无梯度计算、不更新任何权重。
3. 定位为首个面向 transformer 整数 AxM 的免训练补偿方法，也是首个把整数 AxM 用于十亿参数 LLM 的工作；配套 AxM 脉动阵列核。

## 关键结果与一句话评价

ViT 上平均运行速度比 SOTA 重训练方法 TransAxx 快 11.1× 且平均精度略高；Llama-2-7B 在 RTX 4090 上校准 1.4 小时、精度几乎无损；AxM 核面积/延迟/功耗最多分别降低 24.0%/19.8%/34.9%。

一句话评价：TAME：给每个近似 GEMM 配 scale/bias 的"免重训练补丁"，让整数 AxM 在 7B LLM 上从不可能变成 1.4 小时校准。
