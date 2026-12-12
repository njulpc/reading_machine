# ProofKV: Compiling Complete Evidence Chains into Reusable KV Memory for Structured-Evidence QA

- **arXiv ID**: 2612.14415
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CL
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 多跳 QA 的证据链编译式 KV 内存
- **一句话总结**: ProofKV：证据链编译式 KV 内存，512 token 预算下多跳 QA F1 超独立打分 +13.32。

## 方法要点

1. 文档单次读入可复用证据索引，小打分器为每题组合证据链。
2. 仅对符合 KV 字节预算的证据链做 decoder prefill，保证链完整性而非逐 span 打分。

## 关键结果与一句话评价

MuSiQue 留出集（n=500）512 token 预算下 46.0% 问题保完整金链（同打分器独立排序仅 27.0%）；5 个结构化证据 QA 任务×2 解码器×128/256/512 token 精确预算下每个格子都是最佳紧凑方法，较同打分器独立 ranking +13.32 F1。

一句话评价：ProofKV：证据链编译式 KV 内存，512 token 预算下多跳 QA F1 超独立打分 +13.32。
