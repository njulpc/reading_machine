# A Memory You Can't Recall Is No Memory at All: MEMENTO for Query-Agnostic KV Cache Compression in Multi-Turn Inference

- **arXiv ID**: 2612.10360
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.LG（多轮推理 KV 压缩 / 查询无关驱逐）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 多轮 agentic 推理的查询无关（query-agnostic）KV cache 压缩：用"重读"（rereading）把模型自身注意力变成未来可用性测试。
- **一句话总结**: MEMENTO 借 Tulving & Pearlstone 的可用性-可及性（availability-accessibility）区分：缓存中存在≠注意力可召回；查询无关策略（位置/key 几何/注意力统计）不过拟合当前提示但盲目，查询相关策略（当前请求注意力）专门化但过拟合；MEMENTO 像作家重读刚写内容，给 token 两个角色（已写+重读），重喂 token 复用该步的权重与缓存读取，打分仅花 1+ε 前向/步；几何分析（3.2）表明在显式覆盖与值分离条件下，这些 token 对更多未来查询可及；BrowseComp-Plus、τ²-bench、SWE-bench Verified 上两个 30B 推理模型超越驱逐基线，Muse-Glimmer-30B 近匹配全缓存精度。

## 研究背景与动机 (Background & Motivation)

- 多轮 agentic 工作流无限制增长 KV cache（推理、工具调用、观察累积），有限预算迫使驱逐。
- 查询无关策略评分盲目；查询相关策略对未见提示过拟合——agentic 会话是流式解码，每步 memory-bound。
- 动机：重读记忆上下文，把模型自身注意力当作"后续轮次可能 attend 哪些缓存 token"的测试。

## 核心方法与创新点 (Methodology & Innovations)

1. **交错重读（2 节）**: token 双重角色（已写+重读），流式记忆。
2. **免费打分**: 重喂复用该步权重/缓存读取，1+ε 前向/步。
3. **几何分析（3.2）**: 覆盖与值分离条件下，重读选中的 token 对未来查询更可及。
4. **查询无关**: 避免对当前提示过拟合。

## 实验设计与结果 (Experiments & Results)

- **主结果**: 三基准（BrowseComp-Plus、τ²-bench、SWE-bench Verified）× 两 30B 模型，超驱逐基线；Muse-Glimmer-30B 近匹配全缓存。
- **效率**: 打分 1+ε 前向/步。

## 局限性与未来展望 (Limitations & Future Work)

- 近匹配而非超过全缓存，极端长会话的累积退化未量化。
- 覆盖与值分离条件的实际满足度依赖模型与任务。
- 1+ε 前向的 ε（重读实现开销）具体值未在档案中。

## 学术启发 (Takeaways for My Research)

1. **"可用性≠可及性"是 KV 压缩的正确概念框架**: 驱逐策略的目标是"未来可召回"而非"过去重要"——重读是把未来可及性变成可测信号的直接方法。
2. **借道该步已付费的内存读取**实现近免费打分，是 memory-bound 场景下杠杆最高的设计：任何每步附加计算都应先问"能否摊进已有的权重/缓存读取"。
3. 与 09298（内容复用）、09983（摘要+outlier）并读，构成 agentic KV 管理的三条互补路线。
