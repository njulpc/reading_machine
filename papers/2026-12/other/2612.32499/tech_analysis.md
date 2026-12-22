# ORDO-GS: Observability-guided Rate-Distortion Optimization for Dynamic Gaussian Splatting Compression

- **arXiv ID**: 2612.32499
- **提交日期**: 2026-12-20（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 动态高斯溅射压缩的可观测性引导率失真优化：渲染敏感度诊断 + 结构约减 + 属性专用压缩。
- **一句话总结**: ORDO-GS：渲染敏感度定量"位置金贵、外观可狠压"，结构约减 + 属性专用压缩双支选优。

## 方法要点

1. 压缩训练好的动态高斯表示需要同时理解参数扰动如何影响渲染图像、以及 primitive 的贡献何时可转移给持久替代物。
2. 提出渲染空间可观测性（render-space observability）诊断渲染图像对参数扰动的期望敏感度；发现显著存储-可观测性错配：位置占存储少但需高精度保渲染质量，外观占存储主导可更激进压缩。
3. 结构约减：重建感知重要性 + 轨迹兼容性决定保留/转移；持久共址引出互补的纯剪枝与统一 delete-merge 两支，由免微调轻量探针选择；属性压缩：局部渲染失真模型导出位置精度先验 + 时间/外观属性的通道专用紧凑表示。

## 关键结果与一句话评价

N3DV 上同 primitive 数比 OMG4 高 0.30 dB 且存储省 12.6%；SelfCap 上高 0.80 dB 且存储省 2.9%；迁移到 Ex4DGS 与共享变形表示（4DGS、Swift4D）率失真一致改善。

一句话评价：ORDO-GS：渲染敏感度定量"位置金贵、外观可狠压"，结构约减 + 属性专用压缩双支选优。
