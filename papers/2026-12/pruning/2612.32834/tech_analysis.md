# LoopPrune: Evolutionary Module Selection with Iterative Execution for Efficient Large Language Model Compression

- **arXiv ID**: 2612.32834
- **提交日期**: 2026-12-20（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 进化式结构化剪枝：把预训练层当作可复用原语库，搜索"跳过/执行一次/循环执行"的动态执行路径。
- **一句话总结**: LoopPrune：把剪枝变成执行路径的进化搜索，"循环执行"让压缩模型在部分基准上反超稠密模型。

## 方法要点

1. 把模型压缩重构为架构再发现过程：模块可被跳过、执行一次或经受控循环迭代，有效深度与参数量解耦，压缩模型仍可保持高推理能力。
2. 混合进化策略 + Multi-Tier Population Initialization：用跨模型精英迁移、结构先验与 Wanda 分数重要性估计分层初始化搜索起点，应对巨大组合搜索空间。
3. 在多个 LLM 家族上全部稀疏度水平达到 SOTA。

## 关键结果与一句话评价

LoopPrune 在所有稀疏度水平刷新 SOTA；其发现的迭代模式让压缩模型在特定基准上匹配甚至超过稠密模型的 zero-shot 推理精度，并在高保留率下保持近无损困惑度。

一句话评价：LoopPrune：把剪枝变成执行路径的进化搜索，"循环执行"让压缩模型在部分基准上反超稠密模型。
