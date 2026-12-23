# Benchmarking Multi-Teacher On-Policy Distillation for Practical Capability Consolidation

- **arXiv ID**: 2612.36522
- **提交日期**: 2026-12-22（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 多教师 on-policy 蒸馏（MOPD）的工业级基准：10 方法 × 6 域 × 3 规模，12,915.4 TPU 时。
- **一句话总结**: MOPD 基准：把工业界主流做法搬上学界评测台，三大发现直接重塑 OPD 研究的问题定义。

## 方法要点

1. 统一平台：标准 OPD 基线、单教师 OPD 方法移植到 MOPD、专用 MOPD 方法三类共 10 个；14 基准、450 个 checkpoint 评估。
2. 规模：六个领域、三个模型尺寸，12,915.4 记录 TPU 小时；成本高昂的专科教师与多域 rollout 全部公开。

## 关键结果与一句话评价

三发现：(1) 朴素 MOPD 已接近教师组合参考，最终精度改进空间有限；(2) 相近最终分掩盖收敛速度/稳定性/多教师算力成本的巨大差异；(3) 单轮表现近同的方法在多轮 agentic 任务上尖锐分化、严重退化。

一句话评价：MOPD 基准：把工业界主流做法搬上学界评测台，三大发现直接重塑 OPD 研究的问题定义。
