# TROPICS: Tropical Geometry for Structured Neural Network Compression through Zonotope Approximation

- **arXiv ID**: 2612.46192
- **v1 提交日期**: 2026-12-28（cs.LG）
- **分析级别**: 基础分析（pruning）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 基于 ReLU 网络热带几何的免数据、非均匀、单遍结构化压缩框架。
- **一句话总结**: TROPICS 把神经元映射为 zonotope 生成元，K-means 聚类合并（输入取均值、输出求和）+ 尺度因子恢复能量 + 尾部幅度剪枝，在 VGG16-BN/CIFAR-10 上以 84.7% 参数削减仅掉 0.58% 精度，且在 ≥87.6% 极端压缩率下明显优于 Neuron Merging。

## 方法要点

1. **热带几何视角**：利用 ReLU 网络的分段线性热带结构，将神经元表示为 zonotope 生成元再做几何聚类，合并规则为输入均值/输出求和。
2. **尺度因子补偿**：显式恢复聚类中损失的信号能量，并推导含/不含尺度两种情况下的逐层几何误差界。
3. **两阶段免训练流程**：先聚类合并、再对最弱剩余单元做幅度剪枝，避免强制不相似生成元合并；无需训练数据与微调，单遍完成。

## 关键结果与一句话评价

VGG16-BN/CIFAR-10：84.7% 参数削减仅 0.58% 精度损失；92.5% 极端压缩率下尺度因子比无尺度变体多保留 30.6% 精度；CIFAR-100 全面优于 Neuron Merging，ImageNet ResNet18 上在同 FLOPs 下超过 TropNNC、CUP 与免数据 Model Folding（轻压缩）。一句话评价：热带几何为结构化剪枝提供了有误差界支撑的几何合并准则，免数据单遍特性对部署友好，但验证仍限于卷积网络与经典基准。
