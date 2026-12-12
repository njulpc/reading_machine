# Knowledge distillation on regression tasks for healthcare time series using neural ordinary differential equations

- **arXiv ID**: 2612.14033
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.LG
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 面向医疗时序回归的残差分布散度蒸馏（Neural ODE 学生）
- **一句话总结**: 残差分布散度蒸馏让 Neural ODE 学生以 Times-MoE 教师大幅超越 LSTM，面向回归与离群点鲁棒性。

## 方法要点

1. 提出新型蒸馏损失：度量学生残差（学生输出与真值之差）分布与教师残差分布之间的散度，而非直接对齐输出。
2. 假设 Neural ODE 特别适合医疗时序蒸馏，且该残差散度损失可缓解离群点影响。

## 关键结果与一句话评价

以 Times-MoE 教师蒸馏的 Neural ODE 学生在医疗时序回归上大幅优于 LSTM 基线，并有效利用教师知识。

一句话评价：残差分布散度蒸馏让 Neural ODE 学生以 Times-MoE 教师大幅超越 LSTM，面向回归与离群点鲁棒性。
