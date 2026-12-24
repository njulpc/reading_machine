# ProFiMoE: Promotion-Aware Multi-Fidelity Inference for Mixture-of-Experts Models

- **arXiv ID**: 2612.38535
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 16:04）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 冻结 MoE 的后路由多保真推理：Light 子网 + Promotion Utility 分配。
- **一句话总结**: ProFiMoE 让未被路由为 Full 的专家也执行低成本 Light 子网，形式化 Full↔Light 升级的边际价值（Promotion Utility）并据此分配计算，改变二元专家执行空间的假设。

## 方法要点

1. 把专家执行空间从二元（Full/跳过）扩展为 Full 或 Light 子网；
2. 指出 Full 贡献不再反映升级边际价值，形式化 Promotion Utility；
3. Promotion-Aware Allocation 在执行前估计效用做升级决策。

## 关键结果与一句话评价

面向冻结预训练 MoE 的推理加速框架；摘要未给出数值。证据边界：基于摘要。
