# Unifying Trajectory and Distribution Supervision for Efficient Two-Step Diffusion Generation

- **arXiv ID**: 2612.12794
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 两步视频生成的轨迹+分布双监督少步蒸馏（StepBridge）
- **一句话总结**: StepBridge：轨迹+分布双监督统一两类少步蒸馏基线，零推理开销。

## 方法要点

1. 沿学生自身诱导的代理轨迹做 on-policy 蒸馏（OPD），保留轨迹级监督。
2. 引入 DMD 式端点匹配，对冻结的参考生成器锚定输出分布质量。

## 关键结果与一句话评价

同时改进两类少步蒸馏基线，且不增加任何推理开销。

一句话评价：StepBridge：轨迹+分布双监督统一两类少步蒸馏基线，零推理开销。
