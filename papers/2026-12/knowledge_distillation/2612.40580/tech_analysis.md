# Do Soft Prompts Reduce Capability Interference in Multi-Teacher On-Policy Distillation?

- **arXiv ID**: 2612.40580
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 16:37）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 多教师 OPD 的能力干扰：共享 soft prompt 能否在多个教师共同监督同一学生时保护既有技能。
- **一句话总结**: 学得少也可以忘得少——研究冻结 LM 上的多教师 OPD：共享 soft prompt 是否（以及如何）保护既有技能免受多教师监督的干扰。

## 方法要点

1. 设定：一个 prompt、多个教师、冻结语言模型的 OPD；
2. 核心问题：soft prompt 隔离能力干扰的效果与机制；
3. 实验对照不同教师组合与干扰度量。

## 关键结果与一句话评价

基于摘要：soft prompt 在特定条件下降低干扰。一句话评价：提示式蒸馏的多教师扩展研究，结论对多任务蒸馏部署有参考价值。
