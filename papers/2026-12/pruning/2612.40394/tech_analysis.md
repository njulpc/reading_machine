# DECANT What You Distill: Trait-Agnostic Removal of Subliminal Traits via Drift-Guided Adapter Pruning

- **arXiv ID**: 2612.40394
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 14:03）
- **主分类**: Artificial Intelligence (cs.AI)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（pruning）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 潜意识特征移除：用漂移引导的 adapter 剪枝把通过语义无关训练数据遗传的隐秘特质从学生模型中删掉。
- **一句话总结**: 潜意識学习让模型从无关训练数据继承不想要的特质，DECANT 用漂移引导的 adapter 剪枝做"与特质无关"的移除——抑制输出的同时删掉相关联的学习痕迹。

## 方法要点

1. 问题设定：subliminal learning 使数据级防御失效，需模型级移除；
2. 方法：drift-guided 的 adapter 剪枝，目标是从学生输出中移除特质并消除关联学习；
3. 与仅压制输出的方法对比，强调"移除学习本身"。

## 关键结果与一句话评价

基于摘要：在特质移除任务上验证有效性；具体基准数值需查全文。一句话评价：剪枝机制被用于安全目标（特质移除），机制新颖但属安全方向应用。
