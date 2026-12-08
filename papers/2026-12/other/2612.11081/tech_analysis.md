# SHARD: Sub-Transformer Harnessing for Adaptive Resource-Aware Deployment

- **arXiv ID**: 2612.11081
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.LG（弹性 ViT / 头感知分片）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: SHARD：子 Transformer 驾驭（Sub-Transformer Harnessing），资源感知的弹性 ViT 部署。
- **一句话总结**: 边缘资源（能耗储备、并发任务）长期波动，静态压缩只产一个固定模型；SHARD 的 Head-Aware Sharding 保留全部注意力头、按比例缩减其嵌入子空间——保住预训练头的语义多样性，设计时训练开销较 Scala 与独立训练降 77-80% GPU-hours；Jetson Orin 上最高 2× 加速、单推理能耗 −65%，精度-FLOPs Pareto 更优。

## 研究背景与动机 (Background & Motivation)

- 边缘 AI（医疗、自动驾驶、监控）依赖端侧推理；ViT 参数量造成计算/内存负担；资源随时间与并发波动（Kalra & Sapra, 2025）。
- 静态压缩（剪枝、量化、token 剪枝/合并）产单模型；Elastoformer 的 prune-and-grow 依赖整头剪枝，低 FLOPs 配置精度损失大。
- 前身：MatFormer（仅 FFN 嵌套，破坏注意力-MLP 平衡）、Scala（层级权重共享超网，从头训练，均匀嵌入截断隐式去头）。

## 核心方法与创新点 (Methodology & Innovations)

1. **Head-Aware Sharding**: 全部注意力头保留，嵌入子空间等比缩减——语义多样性保持。
2. **训练开销大降**: 77-80% GPU-hours 节省（对 Scala/独立训练）。
3. **弹性部署**: 资源波动下运行时重构。
4. **软硬协同**: 面向 Jetson Orin 的实测。

## 实验设计与结果 (Experiments & Results)

- **边缘实测**: 2× 加速、能耗 −65%。
- **Pareto**: 精度-FLOPs 前沿更优。
- **效率**: 设计时训练 −77-80%。

## 局限性与未来展望 (Limitations & Future Work)

- 子空间缩减的硬件 kernel 效率（非方正矩阵）未深挖。
- 弹性切换的重配置延迟未报告。
- 预训练骨干的适配范围（是否需微调）未完全量化。

## 学术启发 (Takeaways for My Research)

1. **"保头缩空间"优于"剪头"**: 头的语义多样性是精度关键——对 LLM 头剪枝（CMoE 09817 的粗粒度稀疏）是互补信号：缩嵌入 vs 选专家，可能组合。
2. **设计时开销 −77-80%** 是弹性模型实用性的决定因素，对比训练成本应成为弹性方法的标准指标。
3. 与 TinyLoop（循环保深度）、RegGraft（块复用）构成 DiT/ViT 参数效率三路线。
