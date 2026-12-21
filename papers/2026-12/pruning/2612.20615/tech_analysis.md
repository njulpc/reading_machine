# ResGraft: Two-Regime Residual-Write Attribution and Selective Grafting for Long-Video MLLMs

- **arXiv ID**: 2612.20615
- **提交日期**: 2026-12-13（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 长视频 MLLM 两阶段 token 压缩：Gram 归因打分 + 兼容性门控的同级嫁接。
- **一句话总结**: ResGraft：归因+嫁接双阶段压缩让冻结 backbone 长视频 MLLM 全面领先基线，token-层再省 42.2%、吞吐 +20.6%。

## 方法要点

1. 第一阶段打分：预计算输出投影的 Gram 归因，经紧凑反事实 DPO 校准，再用方差膨胀因子（VIF）门控，对齐"早期空间整合+解码器中部语义收敛"的两阶段机制。
2. 第二阶段嫁接：兼容性门控的同级（sibling）嫁接替代硬剪枝，每阶段耗时 <1 ms。
3. 每个 backbone 只用一个冻结 checkpoint，无需压缩相关的额外训练。

## 关键结果与一句话评价

在 LongVideoBench、Video-MME、MLVU 上领先全部压缩基线，token-层比 GlimpsePrune 少 42.2%；零样本迁到 InternVL2.5-8B 省 67.2% 算力；EventHallusion 达 34.77% 描述准确率；双副本 serving 吞吐提升最高 20.6%。

一句话评价：ResGraft：归因+嫁接双阶段压缩让冻结 backbone 长视频 MLLM 全面领先基线，token-层再省 42.2%、吞吐 +20.6%。
