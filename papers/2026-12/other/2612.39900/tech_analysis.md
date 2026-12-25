# SpecGS: Frequency-Spatial Support Coupled Gaussian Splatting for Memory-Efficient Large-Scale Scene Reconstruction

- **arXiv ID**: 2612.39900
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 03:47）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 大规模城市场景 3DGS 的显存效率：频域引导的高斯自适应把表示容量优先分给细节区域。
- **一句话总结**: 3DGS 低通特性使高频细节靠过度致密化换取，SpecGS 从图像频响估计高斯级高频证据、耦合空间支撑调节与致密化优先级，配合三阶段优化+自适应收敛触发+DoG 监督，在显著更少高斯基元与更低显存下实现单 GPU 城市级重建。

## 方法要点

1. 频域引导：从图像空间频率响应估计高斯级高频证据；
2. 三阶段优化+ACT 自动调度粗到细分辨率进程；
3. DoG 监督强化高频重建。

## 关键结果与一句话评价

多个城市数据集上以显著更少基元与更低显存取得质量-效率折中，单 GPU 城市级重建可行。一句话评价：把"基元数量"当预算做频域感知分配，是 3DGS 压缩的结构性思路。
