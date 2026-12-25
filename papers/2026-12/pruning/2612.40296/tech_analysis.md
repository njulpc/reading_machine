# MedScissor: Towards General and Efficient Medical Image Understanding with Vision-Language Models

- **arXiv ID**: 2612.40296
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 12:34）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（pruning）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 医学 VLM 的高效化：剪掉高分辨率医学图像产生的大量视觉 token 以降低计算与推理开销。
- **一句话总结**: 高分辨率多图输入给医学 VLM 带来海量视觉 token，MedScissor 以通用剪枝策略削减冗余 token 并控制精度损失。

## 方法要点

1. 面向医学图像理解场景的高分辨率视觉 token 剪枝；
2. 与依赖任务特定先验的现有方法不同，强调跨医学任务的通用性；
3. 在剪枝率与下游任务精度之间做显式权衡。

## 关键结果与一句话评价

论文报告了多种医学任务上的效率-精度权衡，具体逐任务数值表需查全文。一句话评价：医学 VLM 落地的效率工程工作，方法直白但场景刚需。
