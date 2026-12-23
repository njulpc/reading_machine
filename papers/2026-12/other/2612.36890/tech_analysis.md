# RAPID: Relaxed Acceptance for KL-Bounded Speculative Decoding with Target-Trajectory Distillation in Text-to-Speech

- **arXiv ID**: 2612.36890
- **提交日期**: 2026-12-22（v1，abs 页 Submission history）
- **主分类**: Sound (cs.SD)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: KL 约束松弛的 TTS 投机解码：把宽松接受形式化为 KL 预算内接受率最大化并导出最优准则。
- **一句话总结**: RAPID：给"接受多少分布偏差换多少速度"一个 KL 预算下的最优答案。

## 方法要点

1. RAPID：宽松 SD 形式化为 KL 散度预算内的接受率最大化问题，导出最优接受准则——比手工松弛规则更有 principled。
2. 草稿在目标模型生成的轨迹上蒸馏，对齐推理时上下文分布。
3. 面向 TTS：LLM-based TTS 的严格验证接受率低，是松弛方法的主战场。

## 关键结果与一句话评价

较仅目标推理最高 1.96× 加速；速度-质量折中优于已有松弛方法；代码已开源。

一句话评价：RAPID：给"接受多少分布偏差换多少速度"一个 KL 预算下的最优答案。
