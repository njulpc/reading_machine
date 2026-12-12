# Latent Geometry Compression for Spatially Intelligent Multimodal LLMs

- **arXiv ID**: 2612.15037
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 把 3D 基础模型的潜在几何压缩成少量 token 注入 MLLM（GeoZip）。
- **一句话总结**: GeoZip：蒸馏时借 3D 教师、推理时零 3D 成本，用几何 token 换空间智能的干净思路。

## 方法要点

1. GeoZip 将 3D 教师的潜在几何压缩为紧凑 geometry tokens，由轻量预测器训练重构跨视角特征。
2. 训练后教师与预测器均丢弃：推理时既无 3D 编码器也无 3D 标注需求。
3. 可即插即用于不同 MLLM，形成一系列空间理解模型。

## 关键结果与一句话评价

VSI-Bench 上 2B 规模的 GeoZip 超过同规模同骨干的所有对手，并与 4× 更大、推理需重 3D 编码器的模型相当或更优。

一句话评价：GeoZip：蒸馏时借 3D 教师、推理时零 3D 成本，用几何 token 换空间智能的干净思路。
