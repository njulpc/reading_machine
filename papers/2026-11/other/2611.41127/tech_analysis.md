# IndexServe: Disaggregating the Indexer as a Service for Efficient Sparse-Attention LLM Serving

- **arXiv ID**：2611.41127
- **论文标题**：IndexServe: Disaggregating the Indexer as a Service for Efficient Sparse-Attention LLM Serving
- **作者**：Wang、Luo、Hu 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-11-30 13:04:56 UTC，即北京时间 2026-11-30 21:04:56
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2611.41127

## 1. 核心速览

- **研究主题**：稀疏注意力 serving 中 indexer 的 HBM 解耦（indexer-as-a-service）
- **一句话总结**：IndexServe 把 indexer 的 HBM 存储与选择计算从 serving 引擎解耦，消除最后一块随上下文增长的 HBM 状态，在 Ascend A3 上 peak 输出吞吐为 vLLM/SGLang/ECHO 的 2.46–10.35×。

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：稀疏注意力 serving 中 indexer 的 HBM 解耦（indexer-as-a-service）。论文摘要要点如下：

> Sparse attention reduces attention computation by attending to only a small subset of historical tokens. However, the indexer introduced to score all historical tokens still requires HBM storage that grows linearly with sequence length. In long-context serving……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 发现 sparse attention 的 indexer 需对所有历史 token 打分，其 index state 随序列长度线性增长，在低并发下耗尽 HBM
2. 关键洞察：index 选择不需要模型权重，可把 index 内存与计算池化为独立服务
3. 用 direct device-to-device 通信与 graph-compatible runtime 最小化远程选择开销
4. PagedIndex 与 length-aware 动态调度支持变长 index 的分配与调度

## 4. 实验设计与结果 (Experiments & Results)

- Ascend A3 上 DeepSeek-V3.2 与 GLM-5.1 验证，peak 输出吞吐为 vLLM/SGLang/ECHO 的 2.46–10.35×
- DeepSeek-V3.2 超过 120K 上下文时，vLLM Ascend 每 DP 副本仅 2 并发（配置上限 16）
- lightning indexer top-k=2048

## 5. 局限性与未来展望 (Limitations & Future Work)

- 远程选择在每个稀疏层的关键路径上，网络抖动敏感
- index 服务本身成为新的共享故障点
- 只在 Ascend A3 与两个模型验证
- 未讨论 index 一致性与容错

## 6. 学术启发 (Takeaways for My Research)

1. 稀疏注意力把瓶颈从计算转移到 indexer 存储
2. 无权重状态可以服务化并池化
3. 解耦设计要把关键路径开销作为一等约束
