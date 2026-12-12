# Software Techniques to Accelerate Sparse Layers in Very Large Embedding Models

- **arXiv ID**: 2612.15081
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.AR
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: Google TPU SparseCore 上超大嵌入模型（LEM）稀疏层的生产级编译器优化。
- **一句话总结**: 一篇生产实践论文：稀疏嵌入负载的系统瓶颈画像 + 三类编译器优化换来 2.3× 步时间。

## 方法要点

1. 动态窗口流水线与向量拆分：优化 scratchpad 与高带宽内存利用率。
2. mod-sharding 与 LEM 感知调度：避免"热"向量在单芯片上聚集。
3. tile 共享工作队列：消除尾延迟；整体为 Google 生产级 LEM 负载的实战优化综述。

## 关键结果与一句话评价

在多样 Google 生产 LEM 负载上取得 2.3× 步时间加速。

一句话评价：一篇生产实践论文：稀疏嵌入负载的系统瓶颈画像 + 三类编译器优化换来 2.3× 步时间。
