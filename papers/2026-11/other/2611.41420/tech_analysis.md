# SuffiCE: Densifying Supervision for Context Compaction in Agentic Reinforcement Learning with Suffix-Compatibility Estimation

- **arXiv ID**：2611.41420
- **论文标题**：SuffiCE: Densifying Supervision for Context Compaction in Agentic Reinforcement Learning with Suffix-Compatibility Estimation
- **作者**：Xue、Zhou、Tang 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-11-30 15:37:05 UTC，即北京时间 2026-11-30 23:37:05
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2611.41420

## 1. 核心速览

- **研究主题**：agentic RL 中上下文压缩的稠密监督（suffix-compatibility 估计局部奖励）
- **一句话总结**：SuffiCE 用 deferred summarization 获得原上下文下的参考动作，再用 compatibility scoring 比较压缩前后动作似然作为摘要的局部奖励，在 ALFWorld/WebShop/SciWorld 上超过带压缩的 GRPO 2.6–7.3 个百分点。

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：agentic RL 中上下文压缩的稠密监督（suffix-compatibility 估计局部奖励）。论文摘要要点如下：

> Integrating context compaction techniques into agentic reinforcement learning (RL) allows large-language-model (LLM)-based agents to overcome the limit of the context window and to explore and learn more thoroughly on long-horizon tasks. However, current compa……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. deferred summarization：推迟应用摘要，先取得原上下文下的参考动作
2. compatibility scoring：比较原上下文与压缩上下文下这些动作的似然，为摘要提供无额外监督的局部奖励
3. 克服稀疏 outcome reward 无法区分摘要错误与决策错误的信用分配难题与冷启动

## 4. 实验设计与结果 (Experiments & Results)

- Qwen3-4B 与 Qwen2.5-7B-Instruct 上 ALFWorld 成功率 87.6%/97.1%
- WebShop 84.4%/89.0%、SciWorld 79.6%/85.1%，超过带压缩 GRPO 2.6–7.3 pp
- 每步训练时间仅增加 5.7%

## 5. 局限性与未来展望 (Limitations & Future Work)

- deferred summarization 增加一次原上下文前向，长任务下有额外成本
- compatibility scoring 依赖参考动作的似然可比性
- 仅验证三个 agentic 基准
- 学到的摘要模式对分布外任务未验证

## 6. 学术启发 (Takeaways for My Research)

1. 压缩质量需要局部稠密奖励而非仅 outcome 奖励
2. 原/压缩上下文的动作似然差是免费的摘要质量信号
3. 冷启动问题可通过延迟应用摘要绕过
