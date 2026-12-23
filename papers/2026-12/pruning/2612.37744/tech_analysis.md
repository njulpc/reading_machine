# Nested-MoE: Learning a Model Family Across Memory Budgets from One Pretrained MoE

- **arXiv ID**: 2612.37744
- **提交日期**: 2026-12-23（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 一个预训练 MoE 变严格嵌套的整专家子模型族：跨内存预算的轻量两阶段适配框架。
- **一句话总结**: Nested-MoE："推理闭包感知的专家排序+校验保护蒸馏"让一个 MoE checkpoint 输出严格嵌套的子模型族。

## 方法要点

1. 再校准反向专家排序：用符号跨专家交互、刷新层输入与末位保留移除整专家，保护推理闭包（reasoning closure）。
2. 校验保护联合蒸馏：子模型对在同一离线教师响应上训练；小子模型通过校验时阻断大模型对重叠路由专家的直接权重梯度，防止大模型干扰小模型已学对的预测。
3. 产出严格嵌套（nested）的完整专家子模型族，一个 checkpoint 服务多档内存预算。

## 关键结果与一句话评价

7 个多模态 MoE 骨干（Qwen/GLM/DeepSeek）×9 基准：恢复前优于静态专家剪枝基线，恢复后超宽度切片超网络 10-36 点，6 个模型上超 Sandwich KD；半容量时 Qwen3.5-35B-A3B 保教师 97.1% 精度、BF16 权重显存 −45.9%，DeepSeek-V4.1-Flash 保 98.4%、省 134.5 GiB（28.8%）。

一句话评价：Nested-MoE："推理闭包感知的专家排序+校验保护蒸馏"让一个 MoE checkpoint 输出严格嵌套的子模型族。
