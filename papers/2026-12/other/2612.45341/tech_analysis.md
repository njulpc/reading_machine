# VAMANA4D: Compact 4D Gaussian Splatting from Casual Videos

- **arXiv ID**: 2612.45341
- **提交日期**: 2026-12-29（v1，abs 页 Submission history，2026-12-29 02:40）
- **主分类**: Computer Vision (cs.CV)
- **分析日期**: 2026-12-30
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要，未读全文；具体数值以摘要声明为准。

## 核心速览

- **研究主题**: 前馈式紧凑 4D 高斯泼溅：把无位姿随手拍视频编码为 triplanes + anchors + MLP 的码流（平均 4.3MB/16Mbps），手机端可交互解码播放。
- **一句话总结**: 提出跟踪 bounding box 对齐动态 triplane 使标准视频 codec 可高效压缩；表示比最强基线小至少 113× 且质量持平或更优；并发布 Everyday4D 基准（多样相机/物体运动）。

## 方法要点

1. **码流化表示**: triplanes + anchors + MLP 组成可存储/流式传输的 bitstream。
2. **跟踪 bounding box 对齐**: 对齐动态 triplane 让标准视频 codec（H.264/HEVC 类）直接压缩。
3. ** Everyday4D 基准**: 面向日常多样运动的 4D 重建评测集。

## 关键结果与一句话评价

- 平均 4.3MB（16Mbps）；小 ≥113× 且质量 ≥ 最强基线；测试时精修后质量/大小/优化速度全面超场景特定基线。
- **一句话评价**: "借道标准视频 codec 压缩动态场景"是 4DGS 实用化的巧妙路径——4.3MB 的 4D 场景让移动端分发首次现实。
