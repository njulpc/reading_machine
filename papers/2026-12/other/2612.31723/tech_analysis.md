# Big Model, Fixed GPUs: Multi-GPU LLM Inference That Fits, Runs Fast, and Stays Accurate

- **arXiv ID**: 2612.31723
- **提交日期**: 2026-12-19（v1，abs 页 Submission history）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: Qwen3.5-122B-A10B 在 8×A100 40GB 上的系统性部署研究：从装得下、跑得快到保持精度。
- **一句话总结**: 实践指南式研究：大 chunk + TP vLLM 是最大单一胜利（15×），Int4 省 9.5% 时间却丢质量——决策要看精度门槛。

## 方法要点

1. 面向"用已有 GPU 跑大模型"的实际问题，32K–256K prompt + RULER 基准，比较六组设置（负载分摊方式、精度、请求并发等）。
2. BF16 推理演示到 256K；128K 下初始 layer-dispatched runner 中位 105.9 s/请求，大张量并行 vLLM 配置 7.23 s（约 15×）；单增大 prefill chunk 在 1008 项上不丢任何原本答对的项。
3. 低精度给更多缓存容量但速度与质量影响各异：Int4 比默认 BF16 请求时间 -9.5%，360 项上丢 3 个正确答案且不达类别质量要求。

## 关键结果与一句话评价

给出实用决策流程：查内存与请求准入→定位耗时阶段→按工作负载与其必须支撑的精度评估每项改动。

一句话评价：实践指南式研究：大 chunk + TP vLLM 是最大单一胜利（15×），Int4 省 9.5% 时间却丢质量——决策要看精度门槛。
