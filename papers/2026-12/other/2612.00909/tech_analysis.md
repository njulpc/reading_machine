# Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on the Shared System Prompt

- **arXiv ID**：2612.00909
- **论文标题**：Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on the Shared System Prompt
- **作者**：Ampavatina、Eirinaki
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 04:18:28 UTC，即北京时间 2026-12-01 12:18:28
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00909

## 1. 核心速览

- **研究主题**：LLM agent KV cache 逐出策略对共享 system prompt 的影响评估
- **一句话总结**：当 session 只保留 1/8 cache 时，四个按注意力或位置选 token 的逐出策略最多只保留 14% 共享前缀，模型几乎无法回忆工具用法；prefix caching 下保留整个前缀不花额外内存，且使工具文档回忆接近全恢复、命令格式合规率提升 10–22 个百分点。

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：LLM agent KV cache 逐出策略对共享 system prompt 的影响评估。论文摘要要点如下：

> Large Language Model (LLM) agents run long sessions that all begin with the same system prompt, which holds the agent's instructions and the documentation of its tools. Serving engines store this shared prefix once for all sessions, so removing it from the……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 以 SWE-agent 记录 session 评测 7 个已发表逐出策略
2. 按 serving 引擎方式计内存：共享前缀只计一次
3. 测试 Qwen2.5 与 Llama-3.1 四个模型（1.5–14B）
4. 把预算换算为单 GPU 可承载 session 数
5. 测量工具文档回忆与命令格式合规率

## 4. 实验设计与结果 (Experiments & Results)

- 保留 1/8 cache 时，四个策略最多保留 14% 共享前缀，模型几乎无法回忆工具调用方式
- 保留整个前缀在 prefix caching 下无额外内存成本，工具文档回忆几乎全恢复
- 三个模型上命令格式合规率提升 10–22 pp
- 六个策略中五个对 session 自身历史事实回忆无显著负面影响
- Qwen2.5-7B 每 token KV 占 56 KiB，8192 token session 448 MiB

## 5. 局限性与未来展望 (Limitations & Future Work)

- 只测 SWE-agent 一类 coding agent
- 七个策略覆盖有限
- 回忆评估基于格式合规，未测任务成功率端到端影响
- 模型规模 14B 上限

## 6. 学术启发 (Takeaways for My Research)

1. 逐出策略必须感知共享前缀的会计方式
2. prefix caching 改变保留前缀的成本模型
3. 工具文档回忆是 agent 场景的关键评测指标
