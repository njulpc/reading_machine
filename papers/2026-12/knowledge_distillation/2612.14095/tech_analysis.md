# VED-OPD: Visual Evidence Direction-driven On-Policy Distillation for Medical Visual Reasoning

- **arXiv ID**: 2612.14095
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 医学视觉推理中循证方向引导的 on-policy 蒸馏
- **一句话总结**: VED-OPD：视觉证据方向引导的 on-policy 蒸馏，4B 学生达 45.56% 准确率、超直接 OPD 约 5 分。

## 方法要点

1. 通过对比冻结教师在"清晰图 vs 局部退化图"（保留周围解剖结构与 companion 视图）下的预测，识别出视觉证据方向。
2. 以该方向与教师-学生差异的一致性决定修正预算，在 signed support 与 refutation 之间分配，围绕学生构造有界视觉目标。
3. 刻画 VED-OPD 诱导的有效监督，并给出其相对学生的位移理论上界。

## 关键结果与一句话评价

训练集上 4B 学生医学视觉推理准确率达 45.56%，超过直接 on-policy 蒸馏约 5 分。

一句话评价：VED-OPD：视觉证据方向引导的 on-policy 蒸馏，4B 学生达 45.56% 准确率、超直接 OPD 约 5 分。
