# Fast and Accurate 2:4 Pruning with Per-Block Column Permutations

- **arXiv ID**: 2612.33774
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 逐块（H=64 行）列置换的 2:4 半结构化剪枝：格式与 Ampere/Blackwell 稀疏 Tensor Core 内核协同设计。
- **一句话总结**: 每块 64 行各配列置换 + 协同内核：免训练 2:4 剪枝精度逼近非结构化，内核速度接近 cuSPARSELt。

## 方法要点

1. 2:4 是 GPU 上唯一同时加速 prefill 与 decoding 的权值稀疏模式，但剪到 2:4 的精度损失远大于 50% 非结构化剪枝——源于多个重要权重落入同一 4 元组的碰撞。
2. 现有通道置换方法全矩阵共享一个置换；本文把每个权重矩阵按 H=64 行分块、每块独立列置换，进一步减少碰撞。
3. 标准 2:4 内核无法对每块行施加不同置换，故与自定义稀疏 Tensor Core 内核（Ampere/Blackwell 各一）协同设计以消除额外开销。

## 关键结果与一句话评价

免训练方法在 Llama-2-7B/Llama-3.1-8B 上取得比所有免训练 2:4 方法及可学习逐矩阵置换更低的困惑度与更高的 zero-shot 精度：Llama-2-7B WikiText-2 PPL 从 9.9–12.1 降到 7.9（非结构化为 6.8）；优势经 200M token 恢复微调仍保持，10M token 内即超过 MaskLLM 学到的掩码；端到端 fp16 内核 prefill 达 cuSPARSELt 的 95–98% 速度（较稠密 1.30–1.39×）、decode 0.94–1.08×（1.27–1.59×），Blackwell 上 fp8 内核追平或超过 cuSPARSELt。

一句话评价：每块 64 行各配列置换 + 协同内核：免训练 2:4 剪枝精度逼近非结构化，内核速度接近 cuSPARSELt。
