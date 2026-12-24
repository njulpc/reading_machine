# Tapering Neural Networks with Temporally Aggregated First-Order Importance

- **arXiv ID**: 2612.39014
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 20:44）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（pruning）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 渐进剪枝中基于损失容量影响的一阶重要性估计与时间聚合。
- **一句话总结**: TAPER 用"对损失网络容量的影响"做一阶权重重要性打分，并对跨 batch 的重要性分数做时间聚合以抗统计波动，在 CIFAR/ImageNet 的 VGG/ResNet/ConvNeXt 上优于既有渐进剪枝方法。

## 方法要点

1. 按一阶近似估计每个参数对"损失的网络容量"的影响，作为剪枝排序依据；
2. 对渐进剪枝过程中逐 batch 计算的重要性分数做时间聚合，提升对 batch 波动的统计鲁棒性；
3. 兼容 CNN（VGG/ResNet）与更现代的 ConvNeXt 架构，无需额外训练阶段。

## 关键结果与一句话评价

在 CIFAR 与 ImageNet 标准图像分类基准上对照渐进剪枝 SOTA 占优；论文亦指出网络准确率指标会复合结构性偏差。证据边界：基于摘要，逐数据集完整数值未在摘要给出。
