# Rolling KV Caches for Efficient Streaming Inference of Time-Series Foundation Models

- **arXiv ID**: 2612.14237
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.AI
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 时序基础模型流式推理的滚动 KV 缓存（有界陈旧性）
- **一句话总结**: Rolling KV Cache：有界陈旧性跨窗口复用，时序基础模型流式推理 5.2–6.6× 低延迟。

## 方法要点

1. 把跨窗口 KV 复用建模为有界陈旧性：每层 KV 存环形缓冲，快速更新逐出最旧 patch、保留幸存者、只编码新 patch，每 R 次请求全量刷新。
2. 区分两类误差（幸存者 patch 上下文变化、新 patch 读到陈旧 KV），推导条件有限复用界，把缓存误差预算映射到复用年龄。

## 关键结果与一句话评价

TimesFM-3.0 上滚动复用匹配全量重算精度，同时取得 5.2–6.6× 低延迟。

一句话评价：Rolling KV Cache：有界陈旧性跨窗口复用，时序基础模型流式推理 5.2–6.6× 低延迟。
