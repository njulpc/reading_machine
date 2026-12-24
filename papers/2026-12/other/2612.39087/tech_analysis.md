# Reusing Parallel Drafters Across Models and Tokenizers for Speculative Decoding

- **arXiv ID**: 2612.39087
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 21:30）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 跨模型/分词器复用 DFlash 投机解码草稿机。
- **一句话总结**: DraftPort 用小校准集学习新目标隐状态到草稿训练隐状态的仿射映射，不同分词器按字符对齐配对 token，使 Qwen3-4B 草稿机直接加速 Ministral-3-14B 平均 2.3-2.6×，训练算力仅为从头训练的 1/87。

## 方法要点

1. 仿射映射迁移隐状态空间，免重训复用 DFlash 草稿机；
2. 跨分词器：按字符结束位置配对 token；
3. 小校准集即插即用。

## 关键结果与一句话评价

Qwen3-4B 草稿机 → Ministral-3-14B 加速 2.3-2.6×；算力 1/87。证据边界：基于摘要。
