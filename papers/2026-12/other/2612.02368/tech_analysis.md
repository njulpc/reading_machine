# Shorter Sequences, Faster Models: Sequence Length Compression as a Stackable Primitive for LLM Training and Inference

- **arXiv ID**：2612.02368
- **论文标题**：Shorter Sequences, Faster Models: Sequence Length Compression as a Stackable Primitive for LLM Training and Inference
- **作者**：Neumann
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 18:22:21 UTC，即北京时间 2026-12-02 02:22:21
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.02368

## 1. 核心速览

- **研究主题**：原生在压缩序列上运行的 decoder-only LLM 预训练：embedding 与 transformer trunk 之间单个归一化-投影模块，序列长度压缩作为可堆叠原语
- **一句话总结**：所有让注意力更便宜的方法（KV 削减、受限感受野、替换注意力算子）都保持 token 数不变；单一归一化-投影模块（X·h²+2h 参数，<3%）足以预训练原生在压缩序列上运行的 LLM（含自身生成 token）；恰好一次覆盖每个自回归解码状态的训练构造消除训练-推理失配；79M-537M 受控 scaling：537M @2× 压缩近 parity；prefill/decode/training 同时加速，与 GQA 乘性堆叠，1M 上下文 prefill 加速近 X²，无需新 kernel

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：原生在压缩序列上运行的 decoder-only LLM 预训练：embedding 与 transformer trunk 之间单个归一化-投影模块，序列长度压缩作为可堆叠原语。论文摘要要点如下：

> The efficiency of decoder-only LLMs is routinely improved by making attention cheaper per token: reducing KV-cache size, restricting the receptive field, or replacing the attention operator. All of these leave the number of tokens flowing through the network u……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 压缩器：RMSNorm+Concat+Linear+RMSNorm，把 X 个 token 嵌入压成一个超嵌入（X·h²+2h 参数，<3%）
2. 缩放恒等块初始化：1/√X·I_h，使初始超嵌入为方差保持的缩放均值
3. 恰好一次覆盖训练构造：覆盖每个自回归解码状态一次，消除训练-推理失配，除 X 外无超参
4. transformer trunk（含 RoPE）完全不动——RoPE 只看到 T/X 个连续位置

## 4. 实验设计与结果 (Experiments & Results)

- 79M/234M/537M 受控 scaling：压缩退化随模型增长缩小，537M @2× 达近 parity（vs MHA 1× 对照）
- RULER NIAH：全训练范围 8192 token 内单个 token 仍可从压缩上下文检索
- vLLM 实测：prefill 吞吐增益至 7B 规模（随机权重隔离纯架构收益），decode 与 cache-matched GQA 持平
- 与 GQA 乘性堆叠：组合 KV cache 削减 4×/8× 配置；1M 上下文 prefill 加速近 X²
- 对照设计：MHA 基线、GQA 变体、同架构无压缩对照——分离压缩本身与新增组件的开销

## 5. 局限性与未来展望 (Limitations & Future Work)

- 大压缩比下小模型质量退化仍明显（79M 差距大）
- 7B 仅吞吐验证（随机初始化权重），质量外推未验证
- 压缩器增加 <3% 参数（非零开销）
- 压缩上下文中长程检索的上限未探索

## 6. 学术启发 (Takeaways for My Research)

1. 序列长度是可训练属性——压缩它同时缩短网络每一部分（FFN/投影/注意力全受益）
2. 与 GQA/KV 压缩乘性组合——效率方法可堆叠而非互斥
3. 缩放恒等初始化（1/√X·I_h）保方差是关键细节；恰好一次覆盖消除训练-推理失配无需额外超参
