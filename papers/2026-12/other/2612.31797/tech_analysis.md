# ORAS: Opportunistic Runahead for Memory-Constrained Agent Serving

- **arXiv ID**: 2612.31797
- **提交日期**: 2026-12-19（v1，abs 页 Submission history）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 内存受限智能体 serving 的投机前进：prefix 全驻留就插队，否则用部分 KV 起草、逐层向 CPU 全量验证。
- **一句话总结**: ORAS：等待不如前进——部分 KV 起草 + 逐层验证，智能体任务完成时间最高 2.73×。

## 方法要点

1. 智能体多轮调用，每轮请求在 GPU 放不下其大 KV 时只能等待；FCFS 准入让大量 GPU 内存闲置，而这些内存常存着等待请求所需的 prefix KV。
2. ORAS：请求 prefix KV 完全驻留即可越过前面请求；否则等待期间用 GPU 上部分 KV 投机起草 token，周期性对照 CPU 内存完整 KV 验证。
3. 草稿保真：优先保留注意力集中的 KV；验证时经高带宽 CPU-GPU 互连逐层取缺失 KV。

## 关键结果与一句话评价

GH200 上：SWE-bench Lite 上 Seed-OSS-36B 平均任务完成时间至多降 2.73×，BrowseComp-Plus 上 K2-Horizon-7B 至多 1.23×（对比 vLLM+LMCache）。

一句话评价：ORAS：等待不如前进——部分 KV 起草 + 逐层验证，智能体任务完成时间最高 2.73×。
