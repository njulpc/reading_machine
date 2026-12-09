# WaDi: Weight Direction-aware Distillation for Few-step Visual Generation

- **arXiv ID**: 2612.12549
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.CV（少步生成蒸馏 / 权重方向低秩旋转）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 对比一步生成器与多步教师的 U-Net/DiT 权重变化，发现方向变化远大于范数变化且呈低秩结构——方向是蒸馏的关键因素。
- **一句话总结**: 提出 LoRaD（Low-rank Rotation of weight Direction）：把方向变化建模为角度矩阵分解为两个低秩矩阵的可学习旋转，融入 VSD 构成 WaDi；一步图像生成在 COCO 2014/2017 达 SOTA FID 且只训约 10% 参数；四步视频生成在 Wan2.1 双向与因果设置均达 SOTA VBench 总分（约 20% 参数）；并可扩展到 33B MiniMax-H3 音频视频模型取得 VideoGen-Eval 最高总分。

## 方法要点

1. **方向主导分析**：权重变化方向 >> 范数，且低秩——为参数高效适配提供结构先验。
2. **LoRaD 适配器**：角度矩阵低秩分解的旋转参数化，专配扩散蒸馏的方向变化结构。
3. **与 VSD 集成**：WaDi = LoRaD + Variational Score Distillation；即插下游 ControlNet 等管线。

## 关键结果与一句话评价

- COCO 2014/2017 一步生成 SOTA FID（~10% 参数）；Wan2.1 四步视频双向/因果 SOTA VBench（~20% 参数）；33B MiniMax-H3 上 VideoGen-Eval 最高总分。
- **一句话评价**：先测量权重更新结构再设计适配器（方向低秩旋转）的思路对所有参数高效微调/蒸馏都有参考价值；"只调方向不调范数"的观察本身值得在 LLM 蒸馏场景复核。
