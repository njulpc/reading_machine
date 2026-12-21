# Nanbeige4.3-3B: Effective On-Policy Distillation for Strong Compact Agents

- **arXiv ID**: 2612.22025
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 3B 循环 Transformer 紧凑智能体：SFT 与 RL 之间插 on-policy 蒸馏桥接师生差距。
- **一句话总结**: Nanbeige4.3-3B：SFT→OPD→RL 三段式 + 响应级奖励加权，3B 循环模型 41 基准整体打败 9B/15B。

## 方法要点

1. 在 SFT 与 RL 之间插入 OPD 阶段：在学生自己生成的回合上做稠密 token 级教师监督，并以响应级奖励加权，把蒸馏集中在学生有更多东西可学的响应上。
2. 数据管线保留任务多样性，同时上采样关键决策、困难回合与学生错误，过滤教师监督不可靠或改进空间有限的回合。
3. 基于 Nanbeige4.2-3B、以 Nanbeige4.3-33B 为教师增强长程交互能力；Looped Transformer 架构仅 3B 非嵌入参数。

## 关键结果与一句话评价

41 个基准（编程、工具使用、办公、深搜、复杂推理）全面大幅超过全部 ≤4B 基线，并整体领先 9B/15B 模型；9 个 benchmark-harness 组合中 agentic 性能全部第一；快速非思考模式仍超过同尺寸模型的思考模式。

一句话评价：Nanbeige4.3-3B：SFT→OPD→RL 三段式 + 响应级奖励加权，3B 循环模型 41 基准整体打败 9B/15B。
