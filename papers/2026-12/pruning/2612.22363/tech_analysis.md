# CP-VLA: Coding Prior-Guided Visual Token Pruning for Efficient Vision-Language-Action Models

- **arXiv ID**: 2612.22363
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: HEVC 码流 CU 划分深度引导的免神经网络计算 VLA 视觉 token 剪枝。
- **一句话总结**: CP-VLA：视频编码器的 CU 深度是免费的 token 重要性先验，免训练 1.81× 提速。

## 方法要点

1. 观察：VLA 输入视频必经视频编码器压缩，HEVC 的 CU 划分深度编码了空间结构，可作为 token 重要性信号而无需任何神经网络计算。
2. 从 HEVC 码流提取 CU 划分深度并与视觉 token 网格对齐得到 patch 级分数。
3. 深度排序 + 空间覆盖约束选择进入 backbone 的 token；关键帧与编码先验不可用/不可靠时回退为全量视觉输入。

## 关键结果与一句话评价

LIBERO 四个套件上 OpenVLA-OFT 推理延迟 1.81× 提速，任务成功率相对现有剪枝基线有竞争力。

一句话评价：CP-VLA：视频编码器的 CU 深度是免费的 token 重要性先验，免训练 1.81× 提速。
