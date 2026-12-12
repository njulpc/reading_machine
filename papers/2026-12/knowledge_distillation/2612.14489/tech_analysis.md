# H2-DETR: Hierarchical Hybrid Vision Transformer for Real-Time Object Detection

- **arXiv ID**: 2612.14489
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 层级混合 ViT 骨干+多尺度蒸馏的实时目标检测器
- **一句话总结**: H2-DETR：层级混合骨干+多尺度蒸馏，X 型 61.0 COCO AP 且仅为 RF-DETR-2X 41% 参数量。

## 方法要点

1. 高分辨率卷积直接学习细粒度特征、粗分辨率全局自注意力捕获上下文，修复实时 DETR 中 ViT 小目标劣势。
2. 把多阶段骨干特征插值到共同网格，从单网格 plain ViT 教师蒸馏多尺度表示。

## 关键结果与一句话评价

X 型（tiny）在 COCO 上达 61.0 AP，且参数量仅为 RF-DETR-2X 的 41%。

一句话评价：H2-DETR：层级混合骨干+多尺度蒸馏，X 型 61.0 COCO AP 且仅为 RF-DETR-2X 41% 参数量。
