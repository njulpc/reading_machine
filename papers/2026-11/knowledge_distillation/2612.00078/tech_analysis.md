# AdaOPD: Multi-Turn Adaptive On-Policy Distillation of LLM Agents with Prefix Replay

- **arXiv ID**：2612.00078
- **论文标题**：AdaOPD: Multi-Turn Adaptive On-Policy Distillation of LLM Agents with Prefix Replay
- **作者**：Zhou、Liu、Luo 等
- **领域分类**：knowledge_distillation（知识蒸馏）
- **v1 提交时间**：2026-11-30 09:21:54 UTC，即北京时间 2026-11-30 17:21:54
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00078

## 1. 核心速览

- **研究主题**：多轮 LLM 智能体的自适应 on-policy 蒸馏（prefix replay + 源感知加权）
- **一句话总结**：AdaOPD 用 KL projection 分解出 history weight 与 token-prefix weight，自适应选择 replay 历史并按 token 缩放监督，蒸馏 Qwen3-30B-A3B-Instruct 到 Qwen3-8B，100 次更新后 macro 平均 58.7%（ReOPD 57.4%、online OPD 56.5%），rollout 时间约降 75%。

## 2. 研究背景与动机 (Background & Motivation)

知识蒸馏把大模型（教师）的能力迁移到小模型（学生），是“用训练换部署成本”的代表性压缩范式。LLM 时代的蒸馏从静态标签匹配走向 on-policy 轨迹监督，但教师与学生分布不一致、多教师冲突、学生既有能力退化、黑盒奖励注入等问题随之凸显；蒸馏目标、轨迹选择与监督粒度成为新的研究焦点。

针对这一问题，本文聚焦：多轮 LLM 智能体的自适应 on-policy 蒸馏（prefix replay + 源感知加权）。论文摘要要点如下：

> On-policy distillation (OPD) trains a student on its own samples with dense supervision from a teacher, but for multi-turn agents every update must interact with the environment. Prefix replay avoids this cost. It replays histories recorded by the teacher, let……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. prefix replay：回放教师记录的历史，学生只生成当前 turn，教师逐 token 打分，避免与环境交互成本
2. 指出 replay 状态拼接两段异源内容：回放历史学生罕至 + 教师对学生已生成 token 赋低概率
3. adaptive history sampling：按 KL projection 的 history weight 决定训练哪些回放历史
4. adaptive token weighting：按 token-prefix weight（tempered teacher-to-student ratio）缩放逐 token KL 监督

## 4. 实验设计与结果 (Experiments & Results)

- Qwen3-30B-A3B-Instruct → Qwen3-8B 数学推理（Python interpreter）蒸馏
- 100 次更新后六个基准 macro 平均 58.7%，ReOPD 57.4%、已发表 online OPD 56.5%
- 含 replay-pool 打分摊销，每次更新 rollout 时间约降 75%

## 5. 局限性与未来展望 (Limitations & Future Work)

- replay pool 打分引入摊销成本
- KL projection 的 tempered ratio 对超参敏感
- 只在数学推理+Python 场景验证
- 历史回放可能强化教师偏见

## 6. 学术启发 (Takeaways for My Research)

1. prefix replay 的成本优势必须配合源感知加权
2. 教师低概率 token 应降权而非硬对齐
3. 历史采样与 token 加权可由同一 KL projection 统一推导
