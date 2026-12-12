# CTC-Based Token-to-Frame Knowledge Distillation for End-to-End Speech Translation

- **arXiv ID**: 2612.14442
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CL
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: CTC 对齐的 token-to-frame 跨模态蒸馏（端到端语音翻译）
- **一句话总结**: CTC 对齐让 token-to-frame 细粒度跨模态蒸馏成为可能，把文本语义注入语音编码器。

## 方法要点

1. 用 CTC 对齐概率建立文本 token 与语音帧之间的对齐。
2. 帧级 KD 目标：把文本编码器的 token 级语义特征细粒度迁移到语音编码器，克服序列级蒸馏丢弃细粒度特征的缺陷。

## 关键结果与一句话评价

将文本编码器的语义知识细粒度迁移至语音编码器，提升端到端语音翻译。

一句话评价：CTC 对齐让 token-to-frame 细粒度跨模态蒸馏成为可能，把文本语义注入语音编码器。
