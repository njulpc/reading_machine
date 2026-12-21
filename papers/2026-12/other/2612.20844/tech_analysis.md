# Delta-Softmax Attention: Unbounded Recall with Key-Selective Erasure and Constant-Memory Scaling

- **arXiv ID**: 2612.20844
- **提交日期**: 2026-12-13（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 阈值化余弦核的选择性擦除注意力：key 选择性擦除 + 零衰减持久事实 + 物理页删除。
- **一句话总结**: Delta-Softmax：软衰减变物理删除，262K token 状态 12× 压缩还反超满内存 1.6 点。

## 方法要点

1. 阈值化余弦核实现 key 选择性擦除：干扰无关的擦除容量随维度指数增长，同期持久事实零衰减。
2. 页对齐内核 + Survival-Time RoPE 把并行训练期的软衰减转换成推理期的物理页删除，解锁 0.0 B/tok 的 3:1 混合精度与翻倍的 test-time compute 渐近对数斜率。
3. 冻结模型适配：Zero-LoRA 自蒸馏与面向选择性擦除的强化学习（RLSE），仅增 0.38% 参数。

## 关键结果与一句话评价

可解 8× super-rank 覆写，过期页以零困惑度差删除；Qwen3.5-9B 在 2048 MB 下 LongBench v2 达 54.87% 超过满内存的 53.28%；262K token 状态压缩 12.0× 至 689 MB、0.0 B/tok。

一句话评价：Delta-Softmax：软衰减变物理删除，262K token 状态 12× 压缩还反超满内存 1.6 点。
