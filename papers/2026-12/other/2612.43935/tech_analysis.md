# YuLan-Hybrid: A MoE Language Model with Hybrid Linear and Sparse Attention

- **arXiv ID**: 2612.43935
- **提交日期**: 2026-12-28（v1，abs 页 Submission history，2026-12-28 04:20）
- **主分类**: Computation and Language (cs.CL)；交叉 Machine Learning (cs.LG)
- **分析日期**: 2026-12-30
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要，未读全文；具体数值以摘要声明为准。

## 核心速览

- **研究主题**: 低算力预算下的 34B MoE 语言模型（每 token 2B 激活）：混合线性 + 稀疏注意力，512K 上下文，三阶段渐进改造（线性化 → MoE upcycling → 稀疏化）。
- **一句话总结**: 从自研 2.42B dense 模型 YuLan-Mini 出发，经约 1T 额外 token 的三阶段改造得到 YuLan-Hybrid，在数学/编码基准与 agentic 基准上有竞争力；技术报告同时覆盖架构变体、数据策展与 GPU/NPU 训练基础设施。

## 方法要点

1. **混合注意力架构**: 线性注意力 + 稀疏注意力组合支撑 512K 长上下文的高效建模。
2. **三阶段渐进改造**: 线性注意力转换 → MoE upcycling → 稀疏注意力转换，控制每阶段成本。
3. **系统性工程报告**: 架构变体消融、数据策展、跨 GPU/NPU 的训练优化。

## 关键结果与一句话评价

- 34B MoE/2B 激活、512K 上下文；数学/编码/agentic 评测有竞争力（摘要未给逐项数字——证据边界）。
- **一句话评价**: 低资源团队的长上下文 MoE 实践样本——"渐进改造 dense → hybrid MoE"路线对算力受限团队有参考价值，但摘要级证据不足以评估各组件贡献。
