# APRO-MoE: Adaptive Precision Offloading for Efficient SSD-backed MoE Serving

- **arXiv ID**: 2612.16084
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.LG
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: MoE 专家权重的 SSD 卸载 + 自适应精度分层服务。
- **一句话总结**: APRO-MoE："低精度常驻 + 按需精化"的嵌套表示，让超大 MoE 在本地 SSD 上跑得动且几乎不掉点。

## 方法要点

1. 嵌套权重表示：每个专家在内存中常驻可执行的低精度 base，只有"精度升级"才触发 SSD 读且只取缺失的 refinement 数据。
2. 策略：按最近路由历史的累计 gating 权重选择高精度专家，高频专家优先驻 GPU；CPU/GPU kernel 直接作用于嵌套表示并跨 token 复用重构权重。

## 关键结果与一句话评价

Qwen3.5-122B-A10B 与 397B-A17B 上：prefill 吞吐为最快 SSD 卸载基线的 10.0–20.9×，单请求 decode 2.1–2.6×；16 并发聚合输出吞吐 19.75×/9.86×；MMLU/HellaSwag 与全精度基线差 0.3 分以内。

一句话评价：APRO-MoE："低精度常驻 + 按需精化"的嵌套表示，让超大 MoE 在本地 SSD 上跑得动且几乎不掉点。
