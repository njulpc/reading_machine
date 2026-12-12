# Score Frames, Select Tokens: Question-Weighted Cross-Frame Token Coverage for Video Large Language Models

- **arXiv ID**: 2612.14545
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 帧级打分+token 级选择的视频 LLM 视觉 token 压缩（FraCT）
- **一句话总结**: FraCT：帧打分+token 选择的视频 LLM token 压缩，10%→1% 预算下免训练 SOTA。

## 方法要点

1. 发现 CLIP/SigLIP 主要把文本与全局图表示对齐而非 patch 对齐，导致 question-token 相似度选 token 反而不如 question-agnostic。
2. 因此用帧级打分（相关性更可靠）+token 级选择（粒度更细），按问题加权跨帧 token 覆盖。

## 关键结果与一句话评价

10%→1% 预算下免训练方法达到 SOTA。

一句话评价：FraCT：帧打分+token 选择的视频 LLM token 压缩，10%→1% 预算下免训练 SOTA。
