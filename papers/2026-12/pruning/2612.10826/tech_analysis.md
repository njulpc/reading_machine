# PLD-Prune: Training-Free Visual Token Reduction via Pseudo-Label-Guided Logit Decomposition

- **arXiv ID**: 2612.10826
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.CV（VLM token 剪枝 / 免训练）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 免训练的视觉 token 缩减：用中间层 top-1 token 作伪标签，按各视觉 token 经其源位置路由到该伪标签 logit 的直接贡献排序。
- **一句话总结**: PLD-Prune 在 LLaVA-1.5-7B、LLaVA-NeXT-7B、Qwen3-VL-8B 上一致取得跨基准最佳平均性能；动机分析显示注意力类方法倾向保留高度显著区域附近的邻近 token，空间覆盖窄、冗余大；中间层 top-1 与最终层 top-1 的一致率支持其作为语义代理（Qwen3-VL 中间层波动更大，指导剪枝层选择）。

## 研究背景与动机 (Background & Motivation)

- 文本无关剪枝：视觉编码器注意力分数选显著 token 并合并相似 token；考虑重要性与冗余；DivPrune 用浅层 text-to-vision 注意力；PyramidDrop 随 decoder 深度渐进缩减；自适应逐层按注意力矩阵冗余剪。
- 注意力类方法保留围绕少数高显著区域的邻近 token，空间覆盖窄、冗余可观（图 1a）。
- 观察：把预训练预测头施加于不同中间层隐状态，解码为词表分布，其 top-1 与最终层 top-1 的一致率跨层变化——中间层 top-1 可作当前预测的语义代理。

## 核心方法与创新点 (Methodology & Innovations)

1. **伪标签引导**: 取中后段 LLM 层解码的 top-1 token 为伪标签（图 1b）。
2. **logit 分解排序**: 按视觉 token 经源位置路由到该伪标签 logit 的支持性直接贡献排序——直接衡量"该 token 对当前预测的证据量"。
3. **剪枝层选择指导**: 用逐层 top-1 一致率曲线选剪枝施加层（Qwen3-VL 中间层波动更强，选择更敏感）。
4. **免训练即插即用**: 三骨干一致最佳平均分。

## 实验设计与结果 (Experiments & Results)

- **设置**: LLaVA-1.5-7B、LLaVA-NeXT-7B、Qwen3-VL-8B，多基准。
- **结果**: 跨基准最佳平均性能（一致）。
- **分析**: 注意力方法空间覆盖缺陷的量化；逐层 top-1 一致率曲线（剪枝层选择依据）。

## 局限性与未来展望 (Limitations & Future Work)

- 伪标签依赖预测头校准，中间层语义漂移（尤其 Qwen3-VL）可能引入排序噪声。
- 单伪标签（top-1）丢失多答案分布信息，多伪标签扩展未探索。
- 限于三个骨干，向 InternVL 等架构迁移需重调剪枝层。

## 学术启发 (Takeaways for My Research)

1. **"语义代理"排序是注意力排序的正交补充**: logit 分解直接测 token 对预测的证据贡献，比注意力分数更贴近任务——对 KV 稀疏化（用中间层预测指导缓存驱逐）有直接移植价值。
2. **逐层一致率作为剪枝层选择工具**是低成本可复用的诊断手段。
3. 与 RLTR（10406）对照：免训练 PLD-Prune 与学习式 RLTR 各擅胜场，实际部署按训练预算选择。
