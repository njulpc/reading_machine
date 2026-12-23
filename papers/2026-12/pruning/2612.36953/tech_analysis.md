# FuturePS: Source-Level Causal Patch Sampler for Efficient Active Video Perception

- **arXiv ID**: 2612.36953
- **提交日期**: 2026-12-22（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 源级因果 patch 采样：稀疏预览+历史视觉记忆决定下一时刻采集哪些 patch，感知与理解统一。
- **一句话总结**: FuturePS：token 丢弃率直接变成传感/传输带宽节省，是主动感知范式下剪枝的自然形态。

## 方法要点

1. 轻量因果 patch 采样器：每决策时刻获取稀疏预览，结合观测变化与历史视觉特征记忆，识别下一帧最有信息量的 patch。
2. 严格采集因果性：只用已观测信息决定采集，可直接对接真实稀疏采集硬件。
3. 任务驱动：采样目标对齐下游视觉理解任务而非重建。

## 关键结果与一句话评价

SSv2：70% patch 丢弃保 97.6% 全 token 精度、FLOPs −73.8%；VideoMME：Qwen2.5-VL-3B 80% 丢弃保 98.6%、LLM prefill 6.77×；与主动稀疏采集系统集成验证了从稀疏采集到稀疏理解的端到端管线。

一句话评价：FuturePS：token 丢弃率直接变成传感/传输带宽节省，是主动感知范式下剪枝的自然形态。
