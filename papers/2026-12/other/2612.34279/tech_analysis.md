# LinTree: Hierarchical Tree Compression and Phase-Synchronized Prefixing for Constant-Cost Long-Context Inference

- **arXiv ID**: 2612.34279
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 冻结模型的即插即用线性化适配器：首层后接查询引导层级树，把长输入压成固定 256-token 前缀，主干计算与长度无关。
- **一句话总结**: LinTree：256-token 前缀让冻结模型获得与长度无关的主干成本，128K NIAH 不掉点还快 15.1×。

## 方法要点

1. 线性时间替代方案的两难：状态空间模型需从头预训练；改造类方法（注意力蒸馏、token 剪枝）要么大改 backbone 微调、要么牺牲精确事实召回。
2. LinTree 附加在首层之后，不改基座参数：查询引导的层级树把长输入压成固定 256-token 前缀，主干计算对上下文长度恒定，支持 split-compute 部署。
3. 相位同步位置索引 + 局部 copy-pointer 机制保 token 顺序与逐字召回，主干免重训。

## 关键结果与一句话评价

冻结 27B 模型适配约 2.5 小时（1000 步、单张 80GB GPU、8K 序列）；Gemma-3-27B-IT、Mistral-7B、Qwen3-14B 外推至 128K：全上下文基座爆显存或丢失检索能力处，LinTree 保持高 NIAH 准确率且 2 秒内完成（快 3.6×–15.1×），单文档 LongBench 质量持平全上下文且困惑度更低。

一句话评价：LinTree：256-token 前缀让冻结模型获得与长度无关的主干成本，128K NIAH 不掉点还快 15.1×。
