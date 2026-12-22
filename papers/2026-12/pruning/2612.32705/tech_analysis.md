# PathMambaVLM: Mamba-Driven Token Compression for Whole-Slide Pathology Vision-Language Models

- **arXiv ID**: 2612.32705
- **提交日期**: 2026-12-20（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 病理全切片 VLM 的 Mamba 固定长度视觉前缀压缩：LLM 推理成本与切片大小解耦。
- **一句话总结**: PathMambaVLM：Mamba 把万级 patch 压成定长前缀，TCGA 78.05% 且 LLM 侧 FLOPs 省 4×。

## 方法要点

1. 全切片含数万组织 patch，现有 slide 级 VLM 把与 patch 数成比例的可变 token 数送入 LLM，推理成本与切片大小直接耦合。
2. PathMambaVLM 用 Mamba 编码器把任意数量 patch 嵌入压成固定长度视觉前缀；两阶段训练：视觉-语言对齐 + LoRA 指令微调，支持可选记忆扩展。
3. 固定长度前缀让资源受限临床部署获得可扩展路径。

## 关键结果与一句话评价

SlideBench-VQA (TCGA) 总体准确率 78.05%，LLM 侧推理 FLOPs 比现有 slide 级 VLM 低 4 倍以上；跨域 SlideBench-VQA (BCNB) 7 个子任务无域内训练平均 55.86%。

一句话评价：PathMambaVLM：Mamba 把万级 patch 压成定长前缀，TCGA 78.05% 且 LLM 侧 FLOPs 省 4×。
