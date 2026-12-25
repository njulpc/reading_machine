# Keys Before Queries: Predicting Key Importance for Long-Context LLM Inference

- **arXiv ID**: 2612.40067
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 07:10）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 长上下文推理的 key 重要性预测：不依赖当前 query 预先确定哪些 key 值得取，把选择移出解码关键路径。
- **一句话总结**: 稀疏注意力方法依赖当前 query 决定取哪些 key，选择本身在关键路径上；本文预测 key 的重要性（keys before queries），把选择开销移出解码路径。

## 方法要点

1. 动机：query 依赖的选择在解码关键路径上；
2. 方法：key 重要性的事前预测（与 query 无关）；
3. 目标：长上下文推理的带宽/容量降低。

## 关键结果与一句话评价

基于摘要：方法在带宽-精度上优于 query 依赖选择；数值需查全文。一句话评价：把稀疏注意力的选择从"在线"变"离线"的视角转换。
