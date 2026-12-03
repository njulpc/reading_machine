# Student Decisions Also Matter in On-Policy Distillation

- **arXiv ID**：2612.01081
- **论文标题**：Student Decisions Also Matter in On-Policy Distillation
- **作者**：Liu、Pan、Zhang 等
- **领域分类**：knowledge_distillation（知识蒸馏）
- **v1 提交时间**：2026-12-01 06:25:24 UTC，即北京时间 2026-12-01 14:25:24
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01081

## 1. 核心速览

- **研究主题**：On-policy 蒸馏（OPD）中学生既有能力退化问题：教师在学生本来能答对的轨迹上把学生带错，提出选择性自锚定（SSA）保护学生已有能力
- **一句话总结**：SSA 识别学生已能产出正确答案的轨迹，定位教师分配概率低于学生的 token（即师生分歧位置），在这些位置施加与分歧成正比的“阻力”，降低冲突处的教师学习压力——相比基线减少既有能力损失，同时学到更多新知识并取得更好 benchmark 表现

## 2. 研究背景与动机 (Background & Motivation)

知识蒸馏把大模型（教师）的能力迁移到小模型（学生），是“用训练换部署成本”的代表性压缩范式。LLM 时代的蒸馏从静态标签匹配走向 on-policy 轨迹监督，但教师与学生分布不一致、多教师冲突、学生既有能力退化、黑盒奖励注入等问题随之凸显；蒸馏目标、轨迹选择与监督粒度成为新的研究焦点。

针对这一问题，本文聚焦：On-policy 蒸馏（OPD）中学生既有能力退化问题：教师在学生本来能答对的轨迹上把学生带错，提出选择性自锚定（SSA）保护学生已有能力。论文摘要要点如下：

> On-policy distillation (OPD) has emerged as an effective approach for large language model (LLM) self-improvement. However, we identify a overlooked issue: OPD can degrade the student's existing competence. On cases where the student can solve correctly, t……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 轨迹级判定：g(y)=1 当学生奖励 R>0（轨迹正确），此时进入 SSA 保护分支；g(y)=0 时执行标准 OPD 目标
2. token 级冲突检测：定位教师概率低于学生的 token 位置（教师与学生选择不一致）
3. 自适应锚定：在冲突位置施加与师生 KL 分歧成正比的阻力，动态降低蒸馏强度
4. 设置：DAPO-Math-17K 数学推理，Qwen3-1.7B 学生 + 4B-RL/8B-RL/32B-RL 三种强化教师

## 4. 实验设计与结果 (Experiments & Results)

- 动机实验：4B-RL 教师的 OPD 在多指标上退化学生既有正确行为（图 1b/1c 展示蒸馏前后“会→不会”的题目比例）
- SSA 相比基线减少既有能力损失，同时获取更多新知识，多个数学推理测试基准表现更好
- 教师越大，退化越明显——能力退化与教师规模正相关的实证

## 5. 局限性与未来展望 (Limitations & Future Work)

- 仅在数学推理任务上验证，通用对话/代码等未覆盖
- 锚定强度超参数需调，过强会阻碍新知识获取
- 依赖教师 token 概率可得（白盒/概率访问），黑盒教师不适用
- 对教师远强于学生的场景，保护机制可能过度保守

## 6. 学术启发 (Takeaways for My Research)

1. OPD 是双刃剑：既能注入新知识，也会退化学生既有能力——蒸馏评估要分“新获得/旧保持”两本账
2. token 级师生分歧是冲突位置的可靠信号，可选择性降低该处蒸馏强度
3. 选择性监督（只在该学的地方学）是 KD 的重要方向，而非全轨迹均匀加压
