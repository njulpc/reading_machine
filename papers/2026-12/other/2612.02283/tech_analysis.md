# Anchor: Amortized KV-Cache Compaction for Procedural Skills

- **arXiv ID**：2612.02283
- **论文标题**：Anchor: Amortized KV-Cache Compaction for Procedural Skills
- **作者**：Wang、Wang、Bergner 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 17:35:34 UTC，即北京时间 2026-12-02 01:35:34
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.02283

## 1. 核心速览

- **研究主题**：LLM agent 程序性技能（工具 schema+调用指令）prompt 的摊销 KV cache 压缩：anchoring effect 的识别与修复（ANCHOR），及无 headroom 评估问题的 DomainBench 基准
- **一句话总结**：识别 anchoring effect：知识保持（重建）与指令跟随（工具调用）顺序训练时第二阶段抹去第一阶段存储的大部分知识；ANCHOR 用低权重重建目标锚定的 on-policy 蒸馏训练 emitter 网络（单次前向对未见技能产出压缩 KV 前缀）；4× 压缩下在两个 LLM 骨干恢复 65.1%/58.9% 全上下文工具使用保真度（四个基线 5.5%-45.0%）；DomainBench：716 任务/100 技能，仅带技能可答，工具名/参数键/参数值三级粒度评分

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：LLM agent 程序性技能（工具 schema+调用指令）prompt 的摊销 KV cache 压缩：anchoring effect 的识别与修复（ANCHOR），及无 headroom 评估问题的 DomainBench 基准。论文摘要要点如下：

> LLM agents increasingly rely on long procedural skills: prompts packaging tool schemas and invocation instructions that consume extensive context on every request. KV-cache compaction promises to reclaim this budget by emitting a compacted KV prefix for unseen……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. anchoring effect 诊断：顺序训练两目标时第二阶段灾难性抹去第一阶段存储的知识
2. ANCHOR emitter 网络：on-policy 蒸馏 + 低权重重建目标锚定（Held-On Reconstruction），保知识同时提升工具调用保真
3. 摊销（amortized）设定：单次前向对未见技能产出压缩 KV 前缀（比 per-document 优化更现实）
4. DomainBench：716 任务/100 程序性技能，只有技能在上下文才可答，三级粒度（工具名/参数键/参数值）评分

## 4. 实验设计与结果 (Experiments & Results)

- 4× 压缩：ANCHOR 恢复 65.1%/58.9% 全上下文工具使用保真度（两个骨干），四个基线仅 5.5%-45.0%
- 评估问题实证：部分现有 agentic 基准上强基座无技能上下文也近满分——无 headroom 测量压缩保真
- ablation 分析锚定机制的贡献（5.2 节 What the Anchor Does）
- ANCHOR 在工具名/参数键/参数值三级粒度上均优于基线

## 5. 局限性与未来展望 (Limitations & Future Work)

- emitter 网络需训练（非 training-free），训练成本高
- 4× 压缩仍有约 35-41% 保真度损失，更高压缩比未验证
- DomainBench 规模有限（716 任务），技能分布覆盖面受限
- 技能文档分布与真实 agent 场景可能有差距

## 6. 学术启发 (Takeaways for My Research)

1. 顺序训练两目标的 anchoring effect 是技能压缩的关键失败机制——低权重重建锚定简单有效
2. 现有 benchmark 无 headroom 时无法测量压缩保真——评估压缩前要先验证基准的测量能力
3. 摊销式（单次前向）技能压缩比 per-document 优化更贴合 agent 场景
