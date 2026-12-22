# Enabling DRAM- and Energy-Efficient Pipelined Self-Speculative Decoding of Looped Transformers on an Edge GPU

- **arXiv ID**: 2612.34918
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Hardware Architecture (cs.AR)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 边缘 GPU 循环 Transformer 流水自投机：共享 KV cache + 早退低位 KV + 能感投机控制器。
- **一句话总结**: 边缘循环 Transformer：一个共享 KV + 能感投机，能耗减半到三分之一且精度损失 ≤1.3%。

## 方法要点

1. 边缘单用户解码受小而贵的 DRAM 制约（每 token 要取全部权重与 KV）；循环 Transformer 以更少权重达到更大模型推理精度，但每个循环迭代（LI）单独 KV cache 造成大部分 DRAM 访问与存储。
2. 微调使现有循环 Transformer 让所有 LI 共享一个 KV cache，并改造三项技术适配共享 cache。
3. 早 LI 用更少 KV 位 + 早退（省访问需配合跳过晚 LI）；所有 LI 取同一个选中 KV 子集而非各 LI 子集的并集；能量感知投机控制器只跑省能多于耗能的额外草稿 token。

## 关键结果与一句话评价

Jetson AGX Thor 32K 上下文：相对 SOTA LoopCache，4 个循环 Transformer 每接受 token 能耗降 2.0×–3.5×、DRAM 容量降 2.4×–3.1×；5 个推理/编码任务相对原 BF16 模型平均精度仅损失 0.1%–1.3%。

一句话评价：边缘循环 Transformer：一个共享 KV + 能感投机，能耗减半到三分之一且精度损失 ≤1.3%。
