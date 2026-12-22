# Lock Settled Tokens: Accelerating Continuous Diffusion Language Models by Decoupling State Evolution from Recomputation

- **arXiv ID**: 2612.32271
- **提交日期**: 2026-12-19（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 连续扩散语言模型（ELF）的免训练加速：锁定已稳定生成位置、绕过 Transformer 但继续在采样器下演化。
- **一句话总结**: LST：连续扩散模型也能"锁定稳定 token"，绕过 Transformer 换 5.26× 吞吐还略涨质量。

## 方法要点

1. ELF 等连续扩散 LM 每步用双向 Transformer 重处理全序列，代价高；离散 token 只在采样终点出现，没有可观测量指示哪些计算可复用。
2. 观察：首步条件表示在摘要任务中可复用，而生成分位置的稳定步数差异大；LST 复用首步条件表示、预测稳定后锁定生成位置并打包剩余活跃位置——锁定状态绕过 Transformer 但仍在采样器下演化。
3. 免训练；与减步采样正交。

## 关键结果与一句话评价

3 个 ELF 规模：OpenWebText 吞吐提升 1.27×–1.39× 且困惑度下降；XSum 上配合序列切片达全量重算 5.26× 吞吐，ROUGE-L 从 27.59 升到 28.12；语音条件生成加速 7.48×–11.03×。

一句话评价：LST：连续扩散模型也能"锁定稳定 token"，绕过 Transformer 换 5.26× 吞吐还略涨质量。
