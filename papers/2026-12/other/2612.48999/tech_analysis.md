# Reprise: Adapting Post-Trained Reasoning Language Models for Looping

- **arXiv ID**: 2612.48999
- **v1 提交日期**: 2026-12-31（cs.CL）
- **分析级别**: 基础分析（other，循环模型转换/自蒸馏）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 把现有后训练推理模型转换为循环（looped）模型，在不增参数的情况下扩展计算深度。
- **一句话总结**: Reprise 是首个将后训练推理模型改造为循环模型、并在难推理任务上超过原模型的工作：通过 Loop Residual Injection 架构机制启用循环，再用 Initial-policy Distillation 在模型自身推理轨迹上蒸馏适配，Qwen3-0.6B 平均提升 10.5 分、Qwen3-1.7B 提升 5.0 分。

## 方法要点

1. **Loop Residual Injection**：在现有模型内注入循环所需的残差路径，免从头训练。
2. **Initial-policy Distillation**：以模型自身推理轨迹为蒸馏源，把后训练能力迁移到循环推理模式。
3. **针对后训练模型**：区别于仅适配 base 模型的既有做法，保留指令/推理能力。

## 关键结果与一句话评价

跨推理基准 Qwen3-0.6B +10.5 分、Qwen3-1.7B +5.0 分，超过原非循环模型。一句话评价：循环化方向长期"从头训练太贵、base 适配性能不够"，Reprise 的自蒸馏路径打通了这一环，且目标模型恰是本流水线复现用的 Qwen3 系列，值得后续精读。
