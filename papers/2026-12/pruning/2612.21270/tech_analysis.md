# SensitiveSplat: Feed-Forward Controllable 3D Gaussian Splatting via Rendering Sensitivity and Self Distillation

- **arXiv ID**: 2612.21270
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 前馈 3D 高斯溅射的可控剪枝：渲染敏感度分数（RSS）+ 自蒸馏保真。
- **一句话总结**: SensitiveSplat：RSS 渲染敏感度让前馈 3DGS 连续可调预算，PSNR 最高 +3 dB、渲染 2.4× 提速。

## 方法要点

1. 指出前馈 3DGS 的表示规模随输入视图数而非场景复杂度增长，密集视图下产生冗余高斯；现有后剪枝要么需逐场景优化、要么用启发式重要性度量。
2. 提出 Rendering Sensitivity Score（RSS）：渲染感知的重要性度量，识别低贡献高斯做原则性剪枝。
3. 配套自蒸馏策略在压缩表示中保持几何与视觉保真；基元预算可连续调节、免逐场景优化；RSS 还可作为通用排序信号迁移到已有前馈 backbone。

## 关键结果与一句话评价

多个数据集、多个剪枝水平下重建质量达 SOTA，PSNR 比之前方法最高 +3 dB；渲染提速 2.4×；RSS 作为排序信号可在不重训的情况下改进已有前馈 backbone。

一句话评价：SensitiveSplat：RSS 渲染敏感度让前馈 3DGS 连续可调预算，PSNR 最高 +3 dB、渲染 2.4× 提速。
