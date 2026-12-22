# Fewer Tokens, Fewer Layers: Efficient Vision Token Pruning and On-Policy Distillation to Accelerate VLMs

- **arXiv ID**: 2612.34850
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: VLM 双阶段加速：FlashPruner 无注意力图依赖的 token 选择 + LoFT on-policy 蒸馏训练自投机草稿。
- **一句话总结**: FlashPruner+LoFT：无注意力图的 token 选择管 prefill，on-policy 蒸馏的草稿管 decoding，10% token 换 2× 解码提速。

## 方法要点

1. 既有视觉 token 剪枝主要加速 prefill，且依赖与高效注意力实现不兼容的注意力图/相似度图；长回复下日益耗时的 decoding 阶段被忽视。
2. FlashPruner：轻量模块不靠注意力图选出最有用视觉 token，显著减少 prefill 时间。
3. decoding 阶段采用自投机解码，并理论证明 on-policy 蒸馏保证投机接受率下界；据此提出 LoFT 训练出含 FlashPruner 与 LLM 早层的高效可靠草稿模型。

## 关键结果与一句话评价

MVBench 上 FlashPruner TTFT 提升 1.5×、解码提速 2×，仅用 10% 视觉 token 保持 96.8% 相对精度。

一句话评价：FlashPruner+LoFT：无注意力图的 token 选择管 prefill，on-policy 蒸馏的草稿管 decoding，10% token 换 2× 解码提速。
