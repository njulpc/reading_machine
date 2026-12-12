# CausalViT: A Native Causal Vision Encoder at Million-Token Scale

- **arXiv ID**: 2612.11463
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 百万 token 级原生因果视觉编码器+PatchSelector
- **一句话总结**: CausalViT：百万 token 因果视觉编码器+PatchSelector 移除 60–75% token，256K 上下文 prefill 加速 2.23×。

## 方法要点

1. 3:1 混合时空骨干：帧内双向交互+严格跨帧因果；KDA 以固定大小循环状态传播长程时间上下文，MoTA 提供有界近邻直接访问，配连续时间编码与硬件高效 kernel。
2. 两阶段预训练：先 20B 图文对、再 5B 图文+1M 小时视频文本（caption 与 QA）。
3. PatchSelector：免查询稀疏 token 选择器，移除 60–75% 视觉 token 以降低下游 LLM prefill 成本。

## 关键结果与一句话评价

256K 上下文 prefill 加速 2.23×，常数历史内存下保持细粒度空间语义。

一句话评价：CausalViT：百万 token 因果视觉编码器+PatchSelector 移除 60–75% token，256K 上下文 prefill 加速 2.23×。
