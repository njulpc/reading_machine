# Stronger, Yet Not Better: Demystifying Self-Distillation Initialization

- **arXiv ID**: 2612.31820
- **提交日期**: 2026-12-19（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: OPSD 初始化敏感性研究：更强的学生/教师未必更好；低散度 SFT（LD-SFT）塑造更好蒸馏起点。
- **一句话总结**: 为蒸馏而 SFT：LD-SFT 用低散度 token 加权，让初始化服务 OPSD 而非精度指标。

## 方法要点

1. 跨模型规模、SFT checkpoint、特权信息类型的数百个实验显示：OPSD 对初始化（初始 checkpoint + 特权信息类型）高度敏感，"更强的学生或教师带来更好蒸馏"的常见假设被挑战。
2. 提出两个选择初始化的代理：问题级互补性（教师比学生好多少）与逐 token 师生散度。
3. 散度作用随训练阶段变化：短 SFT 内低散度反映可学习的监督；过拟合后低散度反而意味着没什么可学；据此提出 LD-SFT——上调低散度 token 权重。

## 关键结果与一句话评价

LD-SFT 比 vanilla SFT 产生更好的 OPSD——OPSD 初始化应按下游蒸馏而非按精度来选择或塑造。

一句话评价：为蒸馏而 SFT：LD-SFT 用低散度 token 加权，让初始化服务 OPSD 而非精度指标。
