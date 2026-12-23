# StrideKV: Accelerating Batched Long-Context Decoding via Periodic Reuse of Retrieved KV Cache

- **arXiv ID**: 2612.35527
- **提交日期**: 2026-12-22（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 批量解码的周期复用检索 KV：固定 s=2 步共享调度，消除选择/传输/同步停顿。
- **一句话总结**: StrideKV：批量场景下"别那么勤检索"反而是最优解——简单调度打败自适应机制。

## 方法要点

1. 诊断：批量解码中自适应纠偏的批级纠偏率随 batch 从 13.98% 飙到 83.50%（B=1→32 @15K）；FreeKV 投机召回与计算的重叠率从 71.50% 崩到 3.60%。
2. 观察：相邻 query 选择高度重叠，隔步检索在 99.4% 解码步匹配逐步 top-1 预测。
3. StrideKV：全 batch 共享固定 s 步检索调度——检索步用当前 query 选条目，中间步全体复用 GPU 工作集，消除逐请求选择、CPU-GPU 传输与同步。

## 关键结果与一句话评价

四个模型 × 128K RULER/LongBench v2：s=2 精度与 ShadowKV 差 <0.60 点（RULER）/0.34 点（LongBench v2）；A100 60K-244K 上下文吞吐较 ShadowKV +34.4-66.0%；60K（B=48）较 LServe/TokenSelect/RefreshKV/FreeKV 同后端改造高 4.5-26.2×。

一句话评价：StrideKV：批量场景下"别那么勤检索"反而是最优解——简单调度打败自适应机制。
