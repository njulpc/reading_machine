# Gaze-Only Reading-Goal Classification via Knowledge Distillation From a Word-Aligned Teacher

- **arXiv ID**：2612.00679
- **论文标题**：Gaze-Only Reading-Goal Classification via Knowledge Distillation From a Word-Aligned Teacher
- **作者**：Go、Lee、Go 等
- **领域分类**：knowledge_distillation（知识蒸馏）
- **v1 提交时间**：2026-12-01 01:27:59 UTC，即北京时间 2026-12-01 09:27:59
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00679

## 1. 核心速览

- **研究主题**：阅读目标分类的 gaze-only 蒸馏（word-aligned 教师仅在训练期监督 GRU 学生）
- **一句话总结**：用 word-aligned 教师仅在训练时监督接收时序 fixation 序列的 GRU，OneStop 上平衡准确率比硬标签同款 GRU 高 3.39 个百分点，学生推理时不需文本对齐与语言编码器。

## 2. 研究背景与动机 (Background & Motivation)

知识蒸馏把大模型（教师）的能力迁移到小模型（学生），是“用训练换部署成本”的代表性压缩范式。LLM 时代的蒸馏从静态标签匹配走向 on-policy 轨迹监督，但教师与学生分布不一致、多教师冲突、学生既有能力退化、黑盒奖励注入等问题随之凸显；蒸馏目标、轨迹选择与监督粒度成为新的研究焦点。

针对这一问题，本文聚焦：阅读目标分类的 gaze-only 蒸馏（word-aligned 教师仅在训练期监督 GRU 学生）。论文摘要要点如下：

> Reading interfaces could adapt to whether users read for comprehension or seek specific information. Recent work combines fixation-level gaze with contextual text, requiring fixation-to-word alignment and a language encoder at inference. We instead use a word-……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 教师为 word-aligned（文本+词级 gaze，1,038,945 参数，含冻结 RoBERTa），仅在训练期使用
2. 学生为接收时序 fixation 序列的 GRU（43,797 参数）
3. 训练时 BCE+KD 损失
4. 控制实验：类内打乱教师目标、向教师加入上下文文本

## 4. 实验设计与结果 (Experiments & Results)

- OneStop（reader 与文章均 held-out）上蒸馏使平衡准确率提升 3.39 pp
- reader-clustered bootstrap 区间 [1.75,5.04]，交叉 reader/article [1.30,5.53]
- 打乱教师目标使增益降 1.90 分但不消失
- 向教师加文本对学生无显著收益
- 学生笔记本 CPU 单线程中位/P95 延迟 5.08/16.57 ms

## 5. 局限性与未来展望 (Limitations & Future Work)

- 任务为二分类阅读目标，规模小
- 教师-学生架构差距大，蒸馏上限未知
- 只验证 OneStop 数据集
- gaze 采集设备门槛

## 6. 学术启发 (Takeaways for My Research)

1. 推理时轻量学生的关键是教师只在训练期出现
2. 打乱目标控制验证蒸馏增益不全是标签平滑
3. 文本教师不总能带来额外收益
