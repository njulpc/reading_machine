# Skipped Tokens Are Not a Random Sample: A One-Token Correction for Sparse Attention

- **arXiv ID**: 2612.38347
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 13:10）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 稀疏注意力被跳过 token 的选择偏差修正单 token。
- **一句话总结**: 证明被跳过 token 是高分截断后的非随机尾部而非随机样本，用截断点以下高斯建模得分并导出闭式权重与值（值表达式为新），256 token + 1 个修正 token 即提升长文精度，免训练、几乎零成本。

## 方法要点

1. 指出既有单 token 估计把被跳过 token 当随机样本，忽视截断选择偏差；
2. 用截断点（最弱已读 token 得分）以下高斯建模被跳过得分；
3. 导出闭式权重与闭式值构造单个修正 token，免训练。

## 关键结果与一句话评价

长书籍任务上 4 个 ≤8B 模型，256 token + 修正 token；摘要未给出数值表。证据边界：基于摘要。
