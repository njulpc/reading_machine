# AnomalyPruning: Crop-Adaptive and Attention-Distilled Token Pruning for Industrial Anomaly Detection with Large Multimodal Models

- **arXiv ID**: 2612.40326
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 13:15）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（pruning）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 工业异常检测的多裁剪 token 剪枝：按裁剪自适应剪枝+注意力蒸馏迁移大模型能力。
- **一句话总结**: 工业异常检测用多裁剪高分辨率输入换局部细节，AnomalyPruning 用裁剪自适应剪枝+注意力蒸馏把计算开销压下来。

## 方法要点

1. 裁剪自适应：不同裁剪区域按信息量差异化保留 token；
2. 注意力蒸馏：用大模型的注意力图指导剪枝决策；
3. 目标是在不牺牲异常定位精度的前提下降低 LMM 推理成本。

## 关键结果与一句话评价

基于摘要：在工业异常检测基准上验证了剪枝率-检测精度权衡；逐指标数值需查全文。一句话评价：把 token 剪枝与蒸馏结合的垂直场景应用，裁剪自适应是亮点。
