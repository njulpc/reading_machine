# Super-Mem: A Structure-Preserving Agent Memory Framework for Long-Term Large Language Model Agents

- **arXiv ID**: 2612.34056
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 结构保持的智能体记忆压缩：重叠分配+约束整合保关系，结构保真分数量化漂移。
- **一句话总结**: Super-Mem：记忆压缩的敌人是结构漂移而非信息丢失——提出了对应的诊断指标。

## 方法要点

1. 记忆解析与组织：重叠文本区域融合为连贯记忆单元；不确定性感知重叠分配让歧义记忆保留在有限数量的相关簇中；约束簇整合保上下文与证据信息。
2. 结构保真分（Structural Fidelity Score）：量化压缩前后簇转移模式的变化。
3. 检索时初始上下文不足则自适应补检。

## 关键结果与一句话评价

LoCoMo：所有模型最佳整体 BLEU，超最强基线 6.95 点；LongMemEval-S：最高准确率超 7.60 点；消融显示关系组织是主要贡献，答案质量随结构漂移单调下降。

一句话评价：Super-Mem：记忆压缩的敌人是结构漂移而非信息丢失——提出了对应的诊断指标。
