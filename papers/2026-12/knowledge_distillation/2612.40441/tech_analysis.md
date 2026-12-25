# Why Do So Few Tokens Suffice for On-Policy Distillation? A Gradient-Based Analysis

- **arXiv ID**: 2612.40441
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 14:53）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: on-policy 蒸馏的机理分析：教师只在少数学生 token 上给反馈为何仍有效。
- **一句话总结**: OPD 对学生生成的每个 token 都给反馈，但近期工作表明一小部分就够；本文用梯度分析解释稀疏监督为何有效——回答"哪些 token 值得标注"。

## 方法要点

1. 问题：稀疏监督在 OPD 中为何足够；
2. 方法：基于梯度的分析，用多对教师-学生（数学推理、代码生成、函数调用）验证；
3. 属机理分析，非新方法。

## 关键结果与一句话评价

基于摘要：梯度视角的解释框架。一句话评价：OPD 训练成本优化的理论基础，对蒸馏数据选择有直接指导。
