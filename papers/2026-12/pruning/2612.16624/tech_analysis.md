# Failure Channel Exclusion is All Network Pruning Methods Need

- **arXiv ID**: 2612.16624
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 面向视觉模型（CNN/ViT）的通道剪枝：用逐层输出行为而非静态重要性分数决定剪枝结构。
- **一句话总结**: FCE：先按输出行为排除失效通道，再用 ERHTP 处理逐层差异，是"输出驱动"的剪枝后处理通用框架。

## 方法要点

1. 逐层分析激活输出并把通道行为分为全零、非零、混合三类，直接移除持续输出全零的组件而不影响精度。
2. 提出 Failure Channel Exclusion (FCE) 策略，可作为通用框架叠加到多种剪枝方法之后做结构清理。
3. 进一步提出 Effective-Rank Heavy-Tail Pruning (ERHTP)，基于重尾自正则化理论刻画逐层差异，并可与 FCE 叠加提升。
4. 在 CIFAR-10/100 与 ImageNet 上于 VGGNets、ResNets、MobileNet-V2、DeiTs 等模型验证中高剪枝率下的精度保持。

## 关键结果与一句话评价

摘要报告在中高剪枝率下保持精度（未给统一数值表，证据限于摘要）。

一句话评价：FCE：先按输出行为排除失效通道，再用 ERHTP 处理逐层差异，是"输出驱动"的剪枝后处理通用框架。
