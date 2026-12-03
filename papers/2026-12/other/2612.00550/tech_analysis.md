# Native Compressed Attention: Trainable Attention with Non-Uniform KV Compression

- **arXiv ID**：2612.00550
- **论文标题**：Native Compressed Attention: Trainable Attention with Non-Uniform KV Compression
- **作者**：Fu
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-11-30 23:34:22 UTC，即北京时间 2026-12-01 07:34:22
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00550

## 1. 核心速览

- **研究主题**：可训练的非均匀 KV 压缩注意力（短微调适配 chunk 级压缩 KV cache）
- **一句话总结**：NCA 让现有模型经 2000 步微调在 prefill 与 decode 都跑在 chunk 级压缩 KV cache 上，三个 4B 模型在 4–8× 压缩下平均成绩与未压缩模型相当，Qwen3.5-4B 4× 压缩吞吐最高提升 3.5×。

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：可训练的非均匀 KV 压缩注意力（短微调适配 chunk 级压缩 KV cache）。论文摘要要点如下：

> As agentic workloads demand ever longer contexts, the KV cache has become a major bottleneck in serving, since its memory limits how many requests a GPU can serve and how many earlier prompts stay cached for reuse. Training-free KV compression shrinks the KV c……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 观察：少数 KV token 与注意力头承载大部分测得重要性
2. 跨 token 非均匀压缩：学习的 scorer 在每个 chunk 内保留重要 token 为 anchor，其余合并为 block summary
3. 跨头非均匀：每个头按其对压缩的敏感度分配 anchor 预算
4. 短微调（2000 步、0.2–1.4% 额外参数）适配全注意力与 hybrid 模型

## 4. 实验设计与结果 (Experiments & Results)

- 应用于 Qwen3-4B-Instruct-2507（全注意力）、Qwen3.5-4B（Gated DeltaNet hybrid）、Nemotron-3-Nano-4B（Mamba2 hybrid）
- 2000 步训练、0.2–1.4% 额外参数
- 4–8× 压缩下长上下文与长推理基准平均成绩与未压缩相当，多数设置显著优于现有 KV 压缩方法
- Qwen3.5-4B 4× 压缩下静态批吞吐估计提升最高 3.5×
- 4× 到 16× 每个比率上都是最快且最准的压缩方法

## 5. 局限性与未来展望 (Limitations & Future Work)

- 需要短微调与额外参数，非即插即用
- 压缩比 16× 时收益收窄
- 只在 4B 规模验证
- scorer 对新 domain 的泛化未验证

## 6. 学术启发 (Takeaways for My Research)

1. 非均匀预算分配（token 与头两个维度）是 KV 压缩的关键
2. 短微调可让现有模型适配压缩 cache
3. anchor+summary 的混合表示优于纯逐出
