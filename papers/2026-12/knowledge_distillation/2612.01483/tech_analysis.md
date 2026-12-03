# RISE-DMD: Reward-Improved Self-Evolving Distribution Matching Distillation for Black-Box Reward Optimization

- **arXiv ID**：2612.01483
- **论文标题**：RISE-DMD: Reward-Improved Self-Evolving Distribution Matching Distillation for Black-Box Reward Optimization
- **作者**：Zhou、Zhao、Liu 等
- **领域分类**：knowledge_distillation（知识蒸馏）
- **v1 提交时间**：2026-12-01 10:26:23 UTC，即北京时间 2026-12-01 18:26:23
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01483

## 1. 核心速览

- **研究主题**：把黑盒奖励引入分布匹配蒸馏（DMD）：Reward Score 学习奖励改进的边际速度场，将多步扩散模型蒸馏为奖励优化的少步生成器（RISE-DMD）
- **一句话总结**：黑盒奖励只给最终样本的标量评价，不直接给出 DMD 所需的目标分布或边际速度场；RISE-DMD 的 Reward Score 在当前学生的 on-policy 样本与奖励反馈上训练，DMD 用学到的场更新少步学生，学生再生成下一轮训练数据使目标分布随学生共同演化——SD3.5 Medium 上 6 项偏好与质量指标中 5 项均值最高（含全部 3 项未用于训练的指标），统一 4-NFE 设置下 6 项全最优

## 2. 研究背景与动机 (Background & Motivation)

知识蒸馏把大模型（教师）的能力迁移到小模型（学生），是“用训练换部署成本”的代表性压缩范式。LLM 时代的蒸馏从静态标签匹配走向 on-policy 轨迹监督，但教师与学生分布不一致、多教师冲突、学生既有能力退化、黑盒奖励注入等问题随之凸显；蒸馏目标、轨迹选择与监督粒度成为新的研究焦点。

针对这一问题，本文聚焦：把黑盒奖励引入分布匹配蒸馏（DMD）：Reward Score 学习奖励改进的边际速度场，将多步扩散模型蒸馏为奖励优化的少步生成器（RISE-DMD）。论文摘要要点如下：

> Distribution Matching Distillation (DMD) can distill a multi-step diffusion model into a deterministic few-step generator, but introducing black-box rewards into DMD poses a key challenge: black-box rewards provide only scalar evaluations of final samples and ……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. Reward Score：在学生 on-policy 样本与标量奖励反馈上训练，近似奖励改进的边际速度场
2. DMD 用学习到的场更新少步学生，保持 DMD 蒸馏框架不变
3. 自演化循环：更新后的学生生成下一轮训练数据，目标分布与学生分布共同演化
4. 理论刻画：population-optimal Reward Score 场与各扩散时刻的奖励倾斜目标分布，固定参考约束下的正则化奖励优化解释

## 4. 实验设计与结果 (Experiments & Results)

- SD3.5 Medium 统一 4-NFE 设置：6 项评估指标全部最优
- 6 项中 5 项均值最高，含全部 3 项未用于训练的指标——泛化优于过拟合训练奖励
- Sana 1.6B、DrawBench、OCR：跨模型骨干、跨 prompt 分布有效
- 仅用标量反馈即可优化不可微任务奖励（如 OCR 稳定性）

## 5. 局限性与未来展望 (Limitations & Future Work)

- 多轮自演化训练计算量大
- Reward Score 训练质量依赖学生采样质量（冷启动差）
- 理论刻画在 population 层面，有限样本差距未量化
- 奖励黑客（reward hacking）风险未深入讨论

## 6. 学术启发 (Takeaways for My Research)

1. 黑盒奖励可通过学习“奖励分数场”注入 DMD 蒸馏——标量反馈也能驱动分布级优化
2. 目标分布与学生共同演化是自演化 KD 区别于静态蒸馏的关键
3. 少步（4-NFE）生成器同样可做奖励优化，且未训练指标上不逊——奖励泛化性好
