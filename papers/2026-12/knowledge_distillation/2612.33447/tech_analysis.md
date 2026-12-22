# FPD-KG: LLM-Scored Frontier Posterior Distillation for Efficient Knowledge Graph Question Answering

- **arXiv ID**: 2612.33447
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: LLM 打分的边界后验蒸馏：软轨迹分布同时监督局部图决策与候选排序，轻量学生免在线 LLM。
- **一句话总结**: FPD-KG：LLM 打分变软标签蒸进小模型，KGQA 免在线大模型且竞争力不减。

## 方法要点

1. LLM 为多跳 KGQA 提供强语义引导但反复调用延迟高；蒸馏难点：答案监督不指导局部图决策，单路径模仿脆弱（多条到答案路径语义质量差异大）。
2. FPD-KG：挖掘到答案轨迹，冻结 LLM 对规范化轨迹单元打分级语义偏好，归一化为软轨迹分布；投影到学生推理时可用的边界动作与终点候选，同时监督局部决策与完整候选排序。
3. 轻量 cross-encoder 学生标准推理、零在线 LLM；不确定问题可由可选验证器从学生已有 top-K 候选中挑选。

## 关键结果与一句话评价

MetaQA、WebQSP、ComplexWebQuestions、GrailQA 上以显著更低的推理延迟取得有竞争力的 KGQA 性能，标准推理期间无在线 LLM 成本。

一句话评价：FPD-KG：LLM 打分变软标签蒸进小模型，KGQA 免在线大模型且竞争力不减。
