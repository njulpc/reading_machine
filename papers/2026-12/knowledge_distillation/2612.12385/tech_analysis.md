# LoopDistill: Student-Aware Knowledge Distillation for Looped Language Models

- **arXiv ID**: 2612.12385
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.CL（循环语言模型蒸馏 / 深度特定监督）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 循环语言模型（LoopLM）共享权重、有效深度靠循环次数；常规蒸馏不给中间循环直接监督，且单一教师轨迹对不同循环深度提供不均匀的监督。
- **一句话总结**: LoopDistill 用选定循环深度处学生自己生成的轨迹构造"深度特定监督目标"，每个被选循环按其自身推理行为适配目标，final-loop 锚定梯度对齐缓解深度目标间干扰；Ouro-2.6B-Base 学生、Qwen3-30B-A3B 或 gpt-oss-20B 教师，在 4 个数学推理基准 + LiveCodeBench v5 上平均成绩最高，比最强基线分别高 12.7pp 和 3.5pp。

## 方法要点

1. **深度特定监督**：不同循环深度的 readout 产生不同长度/结构的推理轨迹，各自用自己生成的轨迹做目标，而非统一匹配单一教师轨迹。
2. **final-loop 锚定梯度对齐**：缓解多个深度特定目标之间的梯度干扰。
3. **学生感知（student-aware）**：监督目标来自学生自身行为，教师角色是校准而非替代。

## 关键结果与一句话评价

- 五个基准（AIME24/25/26、OlympiadBench、LiveCodeBench v5）上双教师设置均最高平均成绩：+12.7pp（Qwen3-30B-A3B）、+3.5pp（gpt-oss-20B）。
- **一句话评价**：循环模型的"每圈一个子模型"视角自然引出深度特定蒸馏，与多出口网络（anytime prediction）文献一脉相承，是 LoopLM 训练的标准化组件候选。
