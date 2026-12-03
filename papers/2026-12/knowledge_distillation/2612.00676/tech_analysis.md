# Acquire, Preserve, or Abstain: Student-Aware Factual Knowledge Distillation

- **arXiv ID**：2612.00676
- **论文标题**：Acquire, Preserve, or Abstain: Student-Aware Factual Knowledge Distillation
- **作者**：Ryu、Jo、Kim
- **领域分类**：knowledge_distillation（知识蒸馏）
- **v1 提交时间**：2026-12-01 01:27:13 UTC，即北京时间 2026-12-01 09:27:13
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00676

## 1. 核心速览

- **研究主题**：事实知识蒸馏的获取-保留联合问题（学生感知路由到 acquisition/preservation/abstention）
- **一句话总结**：ApaKD 用 teacher consistency、student stability 与 disagreement 把样本路由到获取、保留或弃权三类，在两个师生对、四个事实 QA 基准上提升保留同时保持选择性获取。

## 2. 研究背景与动机 (Background & Motivation)

知识蒸馏把大模型（教师）的能力迁移到小模型（学生），是“用训练换部署成本”的代表性压缩范式。LLM 时代的蒸馏从静态标签匹配走向 on-policy 轨迹监督，但教师与学生分布不一致、多教师冲突、学生既有能力退化、黑盒奖励注入等问题随之凸显；蒸馏目标、轨迹选择与监督粒度成为新的研究焦点。

针对这一问题，本文聚焦：事实知识蒸馏的获取-保留联合问题（学生感知路由到 acquisition/preservation/abstention）。论文摘要要点如下：

> Knowledge distillation transfers capabilities from large teachers to smaller students, but its impact on retained student knowledge remains underexplored. We formulate factual distillation as a joint acquisition--preservation problem and distinguish acquisitio……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 把事实蒸馏形式化为联合 acquisition-preservation 问题，区分 acquisition hallucination 与 preservation hallucination
2. 受控研究显示：初始学生缺失的正确目标更难获取且更具破坏性，冲突的错误目标引发干扰与覆盖
3. gold-free 路由：按 teacher consistency、student stability 与 disagreement 把样本分入 acquisition/preservation/abstention

## 4. 实验设计与结果 (Experiments & Results)

- 两个师生对、四个事实 QA 基准
- ApaKD 提升 preservation 同时保留 selective acquisition
- 报告 boundary-stratified performance 与 gold-free 路由信号有效性

## 5. 局限性与未来展望 (Limitations & Future Work)

- 只在事实 QA 场景验证，泛化到推理任务未知
- 三路信号阈值需按师生对调节
- abstention 减少有效训练数据量
- 未与完整 retraining 对比成本

## 6. 学术启发 (Takeaways for My Research)

1. 蒸馏的收益要区分获取与保留两类幻觉
2. 无标签的路由信号足以做粗粒度分流
3. 冲突错误目标是覆盖学生知识的主要路径
