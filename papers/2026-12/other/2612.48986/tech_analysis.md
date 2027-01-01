# Letting LLMs' Own Predictions Guide Context Compression through Attention Write Projections

- **arXiv ID**: 2612.48986
- **v1 提交日期**: 2026-12-31（cs.AI）
- **分析级别**: 基础分析（other，上下文压缩/证据定位）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 注意力权重只显示"看哪里"，不显示"写了什么、与预测何干"——上下文压缩应利用模型自身预测信号。
- **一句话总结**: WriteAlign 把每个 attention write 投影到最可能 next token 的 log-prob 对 LM-head 输入的梯度方向上，因正负号投影都可能承载证据而对头、层求绝对值和以避免抵消；每个窗口只需一次 prefill、无反向传播无解码；1,500-token 预算下 LongBench 三个 reader 中两个排名第一，Qwen2.5-7B-Instruct 在 4K–32K 输入上平均端到端 TTFT 降 15%，得分 37.23 对全文上下文 36.61。

## 方法要点

1. **write-预测对齐分数**：用 logit 梯度方向上的投影长度度量句子与模型预测的因果相关性。
2. **绝对值跨头层聚合**：避免正负投影相互抵消。
3. **免训练免解码**：一次 prefill 出分，工程开销低。

## 关键结果与一句话评价

TTFT -15% 且任务得分反超全文（37.23 vs 36.61）。一句话评价：把"梯度投影"引入 prompt 压缩的 scoring 是干净的创新点，反超全文的结果提示压缩还能去噪。
