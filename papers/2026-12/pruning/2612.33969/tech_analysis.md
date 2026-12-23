# Let Tokens Compete Across Frames: Event-Structured Visual Memory Compression for VLN

- **arXiv ID**: 2612.33969
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: VLN 的事件结构视觉记忆压缩：事件锚定帧+锚界定界的时空区间竞争共享预算，免训练。
- **一句话总结**: 事件结构压缩：让帧间 token 竞争而非先选帧再剪 token，免训练拿下 VLN 的精度-效率双赢。

## 方法要点

1. Novelty-Guided Event Anchoring：从候选历史中选事件锚帧，捕捉当前观测与已选锚未覆盖的关键时刻。
2. Anchor-Bounded Spatio-Temporal Compression：有序锚把时间轴切为区间，区间内所有帧 token 与锚 token 竞争同一预算。
3. 当前观测完整保留；无需动作-查询注意力、无需额外视觉编码器前向。

## 关键结果与一句话评价

R2R-CE val-unseen：StreamVLN 成功率 +2.72 个百分点，视觉 token −62.2%，刷新 FLOPs −64.1%、刷新延迟 −25.4%。

一句话评价：事件结构压缩：让帧间 token 竞争而非先选帧再剪 token，免训练拿下 VLN 的精度-效率双赢。
