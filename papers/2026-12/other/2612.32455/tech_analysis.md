# MANTA: Information-Adaptive Context Compression via Matryoshka Tokens and Tolerance-Conditioned Allocation

- **arXiv ID**: 2612.32455
- **提交日期**: 2026-12-20（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 信息自适应上下文压缩：Matryoshka 嵌套 token + 容差条件弹性分配器，把压缩率变成连续推理期条件。
- **一句话总结**: MANTA：压缩率从训练时常数变成推理期条件，信息密的 context 多分 token，域内 +9.3% F1。

## 方法要点

1. 现有上下文压缩在训练时固定单一压缩率（或少数预设），等长上下文获得同等分配而不管信息密度，资源利用低效。
2. 提出最小充分分配准则：分配是"相对满配的超额损失仍低于全局容差"的最小分配；MANTA 把压缩率暴露为连续推理期条件。
3. 两件套：Matryoshka tokens（每个 chunk 的紧凑嵌套表示，任意长度前缀有效）+ 轻量 Elastic Allocator（按容差条件决定每个 chunk 保留多少 Matryoshka token）。

## 关键结果与一句话评价

不同压缩率下一致超过现有方法：域内平均 token-F1 相对最强同压缩基线 +9.3%，域外 +5.4%；归因分析证实改进来自按内容弹性分配。

一句话评价：MANTA：压缩率从训练时常数变成推理期条件，信息密的 context 多分 token，域内 +9.3% F1。
