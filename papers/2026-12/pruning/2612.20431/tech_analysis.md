# MIGPruner: Exploring Adaptive Visual Token Allocation via Marginal Information Gain for Efficient MLLMs

- **arXiv ID**: 2612.20431
- **提交日期**: 2026-12-13（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 免训练渐进式视觉 token 剪枝：LLM 前用边际信息增益定预算、LLM 内用语义涌现增益削弱位置偏置。
- **一句话总结**: MIGPruner：边际信息增益驱动的免训练 token 预算分配，32 token 保住 96.1% 性能，160 token 降 83.4% TFLOPs。

## 方法要点

1. LLM 之前：VMIG 把 token 划分为显著/非显著池，按相对已选集合的边际信息增益打分，用 residual-gain 停止准则自适应决定样本级 token 预算与池分配。
2. LLM 内部：SEG 结合跨层注意力增量与语义涌现层的绝对注意力相关性，在跨模态语义已足够时做任务感知剪枝并削弱位置偏置。
3. SEG 分数在更深一层复用做二次收缩，无需额外重要性估计；整体免训练、渐进式。

## 关键结果与一句话评价

LLaVA-1.5-7B 仅保留 32 个视觉 token 即保持 96.1% 未剪枝平均性能；LLaVA-NeXT-7B 保留 160 token 使延迟降 38.4%、TFLOPs 降 83.4%；3 个代表性 MLLM × 6 个基准上各压缩设置一致优于基线。

一句话评价：MIGPruner：边际信息增益驱动的免训练 token 预算分配，32 token 保住 96.1% 性能，160 token 降 83.4% TFLOPs。
