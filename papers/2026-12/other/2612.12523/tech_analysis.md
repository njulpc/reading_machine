# Tool-Prune: Calibrated Schema Pruning, Sub-Millisecond Offline Quantized Retrieval, and Confidence-Gated Tool Routing for AI Agents

- **arXiv ID**: 2612.12523
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.AI
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: AI Agent 的工具模式剪枝+4-bit 离线检索+置信度门控路由
- **一句话总结**: Tool-Prune：量化检索+剪枝+门控路由三件套，提示词 token 降 87% 且本地工具选择 99% Top-1。

## 方法要点

1. TurboQuant：零依赖 1024 维离线检索器，融合 schema 加权特征提取、语料 IDF Count-Sketch、Fast Walsh-Hadamard 旋转、4-bit 对称 PolarQuant 与 1024-bit 分支无关 SWAR QJL 残差校正。
2. 三执行层统一：离线检索 + 可插拔端侧 WebGPU/WASM 决策模型（webml-kit）+ 云端 TypeSafe 校验。

## 关键结果与一句话评价

提示词 token 降低 87%，本地工具选择 99% Top-1；检索延迟在 Rust SIMD 下 0.040 ms、纯 JS 0.106 ms、纯 Python 0.93–1.45 ms（100 个工具）。

一句话评价：Tool-Prune：量化检索+剪枝+门控路由三件套，提示词 token 降 87% 且本地工具选择 99% Top-1。
