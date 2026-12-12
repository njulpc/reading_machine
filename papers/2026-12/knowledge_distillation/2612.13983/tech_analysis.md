# Decoupled Dual-Consumer Manifold Distillation: Accelerating Frozen Hierarchical Speech Models

- **arXiv ID**: 2612.13983
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.SD
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 层级语音模型 RVQ 解码的流形蒸馏加速（DCMD-Bridge）
- **一句话总结**: DCMD-Bridge：流形蒸馏替代 RVQ 截断，Qwen3-Omni 加速 1.9–2.8× 且闭环生成不被打破。

## 方法要点

1. 诊断：串行 RVQ 解码占静态 KV CUDA 图延迟的 65%（Qwen3-Omni-30B-A3B）、82%（Sesame CSM-1B），融合 vLLM-Omni Talker 下最高 89%。
2. Jacobian 分析归因：消费者响应位于低秩子空间（有效秩压缩 1.9–36.4×、33–93% 子空间不相交），且被丢弃方差 90–98% 不可预测（R²<0.10）。
3. DCMD-Bridge：两个无状态单帧头+可选冻结线性锚点，经冻结消费者端到端非线性蒸馏训练；预训练权重冻结后每个截断帧编译为单帧静态 CUDA 图。

## 关键结果与一句话评价

Qwen3-Omni 上 K=4 时独立图加速 1.9 倍起，整体加速 1.9–2.8×。

一句话评价：DCMD-Bridge：流形蒸馏替代 RVQ 截断，Qwen3-Omni 加速 1.9–2.8× 且闭环生成不被打破。
