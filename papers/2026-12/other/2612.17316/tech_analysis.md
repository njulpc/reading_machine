# VOLT: 3D Medical Foundation Model for Volumetric Latent Tokenization

- **arXiv ID**: 2612.17316
- **提交日期**: 2026-12-11（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-14
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 免报告两阶段预训练的 3D 医学基础模型：体数据潜空间 token 化（含二值球面量化）。
- **一句话总结**: VOLT：报告-free 两阶段预训练+ABSQ 紧凑码字，潜空间质量（+4.19dB PSNR）与下游全面上涨兼得。

## 方法要点

1. Stage-1：Depth Shuffle 重建学习稳健的 through-plane 先验，并用加性二值球面量化（Additive Binary Spherical Quantization, ABSQ）把潜变量离散成紧凑码字。
2. Stage-2：通过 patch 一致性匹配与"冻结的扫描-文本预训练视觉-语言教师"蒸馏对齐临床语义，VOLT 自身训练扫描无需配对报告。
3. 产出语义结构化的潜表示，迁移到分割、分类、VQA、报告生成与合成数据生成。

## 关键结果与一句话评价

体数据重构 PSNR 较 MedVAE 提升 4.19dB；冻结视觉编码器的同协议下游：BTCV Dice +6.30 点、HD95 −2.47、封闭式 VQA 准确率 +1.47 点、报告生成 BLEU +1.65 点。

一句话评价：VOLT：报告-free 两阶段预训练+ABSQ 紧凑码字，潜空间质量（+4.19dB PSNR）与下游全面上涨兼得。
