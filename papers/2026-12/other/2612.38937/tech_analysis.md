# Beyond Fixed Budgets: Efficient KV Cache Eviction via Adaptive Top-p (ATP)

- **arXiv ID**: 2612.38937
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 20:01）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 用 prefill 注意力统计做运行时逐层 KV 保留预算决策。
- **一句话总结**: ATP 把 KV 逐层保留预算从"prompt  unseen 前的固定值"变为 prefill 统计量（注意力集中度+相邻层稳定性）的输出，训练免、逐层自适应、带硬容量上限。

## 方法要点

1. 用 prefill 阶段产生的注意力统计作为运行时信号；
2. 由注意力集中度与相邻层稳定性设定每层每 prompt 的累计质量目标；
3. 在硬容量上限内保留至目标，训练免。

## 关键结果与一句话评价

保留缓存大小成为 prompt 的函数而非固定预算；摘要未给出具体基准数值。证据边界：基于摘要。
