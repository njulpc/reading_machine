# From Enterprise Pipelines to Agent Context: Distilling Compact Models for Schema Lineage

- **arXiv ID**：2612.00941
- **论文标题**：From Enterprise Pipelines to Agent Context: Distilling Compact Models for Schema Lineage
- **作者**：Chen、Yin、Lee 等
- **领域分类**：knowledge_distillation（知识蒸馏）
- **v1 提交时间**：2026-12-01 04:33:55 UTC，即北京时间 2026-12-01 12:33:55
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00941

## 1. 核心速览

- **研究主题**：企业数据管道代码的 schema lineage（列血缘）抽取：将 GPT-4.1 的教师推理轨迹蒸馏到 Qwen2.5-Coder-7B 紧凑模型，使其从多语言生产脚本中恢复长程依赖、变换与聚合关系，供下游 agent 使用
- **一句话总结**：用 SLiCE 评分≥0.95 的 GPT-4.1 推理轨迹做 SFT、再以 Graded SLiCE 分级奖励做 GRPO 的两阶段蒸馏，使 7B 模型达到 GPT-4o 级 pipeline-macro SLiCE（0.5843 vs 0.5764），并把其 lineage 注入 text-to-SQL agent 后将 lineage 依赖问题的执行准确率从 27.4% 提升到 75.0%

## 2. 研究背景与动机 (Background & Motivation)

知识蒸馏把大模型（教师）的能力迁移到小模型（学生），是“用训练换部署成本”的代表性压缩范式。LLM 时代的蒸馏从静态标签匹配走向 on-policy 轨迹监督，但教师与学生分布不一致、多教师冲突、学生既有能力退化、黑盒奖励注入等问题随之凸显；蒸馏目标、轨迹选择与监督粒度成为新的研究焦点。

针对这一问题，本文聚焦：企业数据管道代码的 schema lineage（列血缘）抽取：将 GPT-4.1 的教师推理轨迹蒸馏到 Qwen2.5-Coder-7B 紧凑模型，使其从多语言生产脚本中恢复长程依赖、变换与聚合关系，供下游 agent 使用。论文摘要要点如下：

> Enterprise data pipelines encode operational knowledge in multilingual scripts, yet coding and data agents struggle to recover the long-range dependencies, transformations, and aggregations needed to interpret derived columns. We present a compact-model framew……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. GPT-4.1 将专家标注转化为推理轨迹与结构化答案，作为教师信号
2. SLiCE（Schema Lineage Composite Evaluation）≥0.95 过滤高质量轨迹后 SFT Qwen2.5-Coder-7B
3. GRPO 强化阶段使用 Graded SLiCE 奖励：保留硬合法性约束，同时提供组件级部分分（partial credit）
4. 冻结的 7B specialist 向下游抽取与 text-to-SQL 任务提供四组件结构化 lineage

## 4. 实验设计与结果 (Experiments & Results)

- pipeline-macro SLiCE 0.5843，高于 Gemma 0.5324 与 Qwen-32B 0.4743，低于 Devstral 0.6106，与 GPT-4o 的 0.5764 相当
- text-to-SQL agent 在 lineage 依赖问题上执行准确率从 27.4%（仅匹配元数据、无 lineage）升至 75.0%
- 教师轨迹质量门槛（≥0.95）保证 SFT 数据可靠性，分级奖励比纯硬奖励更适合结构化输出

## 5. 局限性与未来展望 (Limitations & Future Work)

- 仅覆盖 schema lineage 单一任务，领域外泛化未验证
- 依赖 GPT-4.1 教师与专家标注种子，成本高
- 未报告更大学生模型或更多教师的蒸馏上限
- held-out 管道上的泛化规模有限

## 6. 学术启发 (Takeaways for My Research)

1. 紧凑、可本地部署的任务专用模型能从企业代码中恢复结构化知识，且作为 agent 上下文价值巨大（27.4%→75.0%）
2. 分级奖励（硬约束+部分分）是结构化输出蒸馏的有效奖励设计
3. 蒸馏产物作为下游 agent 的上下文，比端到端蒸馏更能解耦任务
