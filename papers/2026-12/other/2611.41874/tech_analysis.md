# 深度技术分析：Millie 2: Streaming a 177-Billion-Parameter Language Model on Phones at Million-Token Context

- **arXiv ID**：2611.41874
- **论文标题**：Millie 2: Streaming a 177-Billion-Parameter Language Model on Phones at Million-Token Context
- **作者**：Krause, Ben
- **领域分类**：other（KV cache/内存压缩等其他方向）
- **v1 提交时间**：2026-11-30 18:49:24 UTC，即北京时间 2026-12-01 02:49:24
- **证据范围**：arXiv 摘要页与官方 HTML 全文
- **原文链接**：https://arxiv.org/abs/2611.41874

## 1. 核心速览

- **研究主题**：手机端 177B 模型的权重/注意力流式加载。
- **一句话总结**：Millie 2 通过 expert residency 预测、Residency-Biased Attention 和共享 scale 训练，让 177B、百万上下文模型在 12GB 手机上运行。

## 2. 研究背景与动机 (Background & Motivation)

大模型的显存与延迟瓶颈不仅来自权重，也来自 KV cache、注意力状态、token 序列和系统内存管理。围绕长上下文 KV cache 压缩、token/前缀复用、内存高效注意力与表示压缩等方向的研究，目标是在不改动权重的前提下降低推理时的内存与计算开销，其难点在于压缩信号的选择与误差在长序列上的累积控制。

本文聚焦的具体问题是：手机端 177B 模型的权重/注意力流式加载。论文在摘要中给出的动机原文为：「Millie 2 runs a 177-billion-parameter language model with a million-token context on a phone with 12 GB of RAM. At that length, its compressed weights and attention data occupy 69.5 GB. On an iPhone 18 Pro, it generates 14.1 tokens/s at short context and 9.9 tokens/s when answering a question about a million-token document. …」（arXiv 摘要原文）。围绕这一问题，本文的方法设计与实验论证见第 3、4 节。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 预测每层将使用哪些 expert，并优先使用已在 RAM 的 expert
2. 把 compressed weights 保持固定，只训练 shared scales
3. Residency-Biased Attention 用早层状态给 compact history index 打分
4. 给已在 RAM 的 K/V block 加分并预取缺失 block
5. 在短上下文和百万 token 问答上评测手机吞吐

## 4. 实验设计与结果 (Experiments & Results)

- 177B 参数、1M token context 在 12GB RAM 手机上运行；压缩权重与 attention data 共 69.5GB
- iPhone 18 Pro 短上下文 14.1 tokens/s，百万 token 文档问答 9.9 tokens/s
- 在 reasoning、coding、instruction-following、agentic benchmarks 上接近 parent model
- 还评估了 browser 与 Android agent

## 5. 局限性与未来展望 (Limitations & Future Work)

- 依赖手机 OS 的存储/内存带宽与专家模型结构
- 流式加载对突发专家切换可能抖动
- 压缩权重和 attention 的具体格式未在摘要中完全展开

## 6. 学术启发 (Takeaways for My Research)

- 超大模型端侧部署的核心是 residency-aware scheduling，而非仅降低权重量化位宽
- attention block 的加载顺序可由早层状态预测
- 冻结低位权重、只训练共享 scale 是恢复质量的高效路径
