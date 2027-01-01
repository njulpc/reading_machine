# TokenDSP: Training-Free Prompt Compression via Spectral Residual and Information-Theoretic Analysis of Token Embeddings

- **arXiv ID**: 2612.49230
- **v1 提交日期**: 2026-12-31（cs.CL）
- **分析级别**: 基础分析（other，免训练 prompt 压缩）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: LLMLingua-2 类监督 token 分类器每次压缩都要数百毫秒与数 GB 常驻内存——能否完全免训练。
- **一句话总结**: TokenDSP 把小冻结编码器的上下文嵌入轨迹当作多通道离散时间信号，用短时傅里叶变换变体恢复局部重要词，另评线性预测编码 innovation 与高斯过程条件方差两种免训练备选，加保护数字/否定/专名的规则覆盖层；与 gpt-4o-mini 端到端（SQuAD/GSM8K/HotpotQA 各 500 例）在共同 60% 保留轴上，三任务均与监督基线统计不可区分（SQuAD 93.2 vs 93.6、GSM8K 82.8 vs 83.6）。

## 方法要点

1. **嵌入轨迹信号化**：STFT 变体做局部重要性恢复。
2. **信息论备选打分**：LPC innovation 与 GP 条件方差。
3. **规则覆盖层**：保护数字、否定词、专名等脆弱 token。

## 关键结果与一句话评价

60% 保留率下与监督基线统计不可区分，零训练零大内存。一句话评价：信号处理视角切入 token 打分新颖且实用，与压缩领域其他频域思路遥相呼应。
