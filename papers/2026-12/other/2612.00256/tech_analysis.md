# Graph-Aware Token Coarsening for Efficient Transformer-Based Wireless Foundation Models

- **arXiv ID**：2612.00256
- **论文标题**：Graph-Aware Token Coarsening for Efficient Transformer-Based Wireless Foundation Models
- **作者**：Erak、Fang、Alhussein
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-11-30 19:32:48 UTC，即北京时间 2026-12-01 03:32:48
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00256

## 1. 核心速览

- **研究主题**：无线基础模型的训练-free 图感知 token 粗化合并
- **一句话总结**：WiCoM 用稀疏测量图与局部信号信息指导 token 合并，20 次 merge/block 时 encoder 计算降 47.9%、吞吐升 69.2%，16 merges 时定位误差比 PiToMe 低 10.5%。

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：无线基础模型的训练-free 图感知 token 粗化合并。论文摘要要点如下：

> Wireless foundation models (WFMs) support IoT applications such as localization, sensing, and radio-frequency (RF) classification, but their dense token sequences make inference costly for resource-constrained devices. Token merging can reduce this cost, yet c……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 在原始 patch 网格上构建 row-path 图，连接相邻 token
2. 连续 edge contraction 合并，保持连续原始 patch 支撑
3. CSI 输入用 graph-Laplacian 引导的合并规则：偏好彼此相似且与邻居相似的对，保留局部独特特征
4. RF waterfall 图像用 signal-aware 变体：按 patch intensity/contrast 优先合并背景对、阻止跨信号-背景过渡合并、融合时给信号特征更大权重
5. 不改模型权重，同时降低 attention 与 FFN 计算

## 4. 实验设计与结果 (Experiments & Results)

- 20 merges/block：encoder 计算降 47.9%，吞吐升 69.2%
- 16 merges/block：定位误差比 PiToMe 低 10.5%、比 ToMe 低 15.4%
- 12 merges/block：sensing 与 RF 平均类准确率分别比 PiToMe 高 1.01 与 3.59 个百分点

## 5. 局限性与未来展望 (Limitations & Future Work)

- 仅无线信号模态（定位/感知/RF 分类），未验证视觉语言
- 合并数固定，无自适应
- 训练-free 合并对深度层 token 的累积漂移未评估
- 图构建假设规则 patch 网格

## 6. 学术启发 (Takeaways for My Research)

1. token 合并应保留测量布局的图结构而非仅特征相似
2. 局部独特特征需要显式保护
3. 信号感知权重可在融合阶段保留关键信息
