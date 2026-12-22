# ReSink: Why Retaining Recurrent State Breaks Attention Sinks in Hybrid LLM

- **arXiv ID**: 2612.32186
- **提交日期**: 2026-12-19（v1，abs 页 Submission history）
- **主分类**: Artificial Intelligence (cs.AI)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 混合模型的注意力sink机理诊断：跨驱逐缝保留线性状态抹除边界 sink，ReSink 只用零初始状态评估边界 token。
- **一句话总结**: ReSink：找出"保留状态破 sink"的根因后，一个 <0.7% 开销的规则修好混合模型 1M token 生成。

## 方法要点

1. 混合模型交错固定大小线性 recurrence 与 softmax 注意力以约束 KV 内存；但驱逐历史 KV 又保留 recurrence 状态会把混合模型推进严重重复循环，纯注意力对照却稳定。
2. 跨 9 个混合家族的诊断：零初始线性状态把任何边界词映射到共享 sink key + 非零 sink value；跨驱逐缝携带短卷积或 recurrent 状态抹除了这个触发器、逐层剥离边界 sink；下游 recurrent 层还依赖该非零 sink value，故纯 Transformer 上有效的零值虚拟 sink 在混合模型中仍引入状态漂移。
3. ReSink：免训练规则——仅边界 token 从零线性状态评估，prefix 状态照常传给后续 token；不占额外 KV 槽、不用特殊 token、避免钉住 sink 的 RoPE 漂移，延迟开销 <0.7%。

## 关键结果与一句话评价

7 种 KV 驱逐策略、3 种稀疏路由、长视频 QA 与中 CoT 推理上一致优于已有 sink 补救；1M token 内保持困惑度稳定与无环生成；直接接入未修改的 vLLM 与 SGLang 显著提升有效吞吐。

一句话评价：ReSink：找出"保留状态破 sink"的根因后，一个 <0.7% 开销的规则修好混合模型 1M token 生成。
