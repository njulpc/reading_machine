# CP-MOPD: Consensus Policy-Guided Multimodal Multi-Expert On-Policy Distillation

- **arXiv ID**：2612.01698
- **论文标题**：CP-MOPD: Consensus Policy-Guided Multimodal Multi-Expert On-Policy Distillation
- **作者**：Wang、Tang、Zhang 等
- **领域分类**：knowledge_distillation（知识蒸馏）
- **v1 提交时间**：2026-12-01 12:44:03 UTC，即北京时间 2026-12-01 20:44:03
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01698

## 1. 核心速览

- **研究主题**：多教师 on-policy 蒸馏中不可靠教师指导与专家间策略冲突问题：共识策略引导的多专家 OPD（CP-MOPD），专长感知动态教师选择+共识引导 token 掩码
- **一句话总结**：每个 token 位置选专长与教学方向对齐最强的专家，并按跨专家教学一致性与正专长对齐过滤监督——不同专家在同一学生轨迹内监督交错 token，实现细粒度跨领域知识迁移；Qwen3-VL-4B 上三类任务平均相对提升 18.4%/12.4%/8.3%，8B 上三类均值全升；约 60%-65% token 级监督被掩码仍提升——监督质量重于数量

## 2. 研究背景与动机 (Background & Motivation)

知识蒸馏把大模型（教师）的能力迁移到小模型（学生），是“用训练换部署成本”的代表性压缩范式。LLM 时代的蒸馏从静态标签匹配走向 on-policy 轨迹监督，但教师与学生分布不一致、多教师冲突、学生既有能力退化、黑盒奖励注入等问题随之凸显；蒸馏目标、轨迹选择与监督粒度成为新的研究焦点。

针对这一问题，本文聚焦：多教师 on-policy 蒸馏中不可靠教师指导与专家间策略冲突问题：共识策略引导的多专家 OPD（CP-MOPD），专长感知动态教师选择+共识引导 token 掩码。论文摘要要点如下：

> Multi-Teacher On-Policy Distillation (MOPD) transfers knowledge through supervision from domain experts on student-generated trajectories, but unreliable teacher guidance and policy conflicts among experts may hinder effective cross-domain capability integrati……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 专长感知动态教师选择：每个 token 位置根据专家专长与教学方向对齐强度选人
2. 共识引导 token 掩码：按跨专家教学一致性+正专长对齐过滤监督，屏蔽不可靠指导
3. 领域专家构建：两个 MLLM 教师分别专精 STEM 全局视觉推理与局部细节识别，用可恢复视觉特权信息（visual cue）增强
4. 学生：Qwen3-VL-4B/8B；12 个 benchmark 覆盖视觉 STEM 推理、细粒度视觉感知、通用视觉理解

## 4. 实验设计与结果 (Experiments & Results)

- 4B 学生：视觉 STEM 推理/细粒度感知/通用理解三类平均相对提升 18.4%/12.4%/8.3%
- 8B 学生：三类平均分全部提升
- 掩码约 60%-65% token 监督仍提升蒸馏效果——60% 的监督可安全丢弃
- 交错 token 监督实现细粒度跨领域迁移（同一轨迹内不同专家负责不同 token）

## 5. 局限性与未来展望 (Limitations & Future Work)

- 教师构建成本高（特权信息+领域专精化训练）
- 共识阈值与对齐度量超参需调
- 仅两个专家、仅视觉任务，更多专家/文本领域未验证
- 特权信息的可恢复性假设可能过强

## 6. 学术启发 (Takeaways for My Research)

1. 多教师 KD 的核心矛盾是教师冲突——token 级共识掩码是有效的仲裁机制
2. 60% token 监督可丢弃仍提升：监督质量重于数量的强证据
3. 专长-查询对齐的动态选人优于固定教师配比
