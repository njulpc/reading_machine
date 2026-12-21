# DARTCache: Dual-Stage Temporal Reuse Planning for Efficient Inversion-Based Editing

- **arXiv ID**: 2612.31063
- **提交日期**: 2026-12-19（v1，abs 页 Submission history，本地时区）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-22
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 免训练的两阶段（inversion + denoising）缓存复用规划，加速 inversion-based 图像编辑。
- **一句话总结**: DARTCache 用单一轨迹替代目标（TVE）联合规划两阶段的刷新位置与预算分配，RF-Inversion/OT-RF 端到端提速 2.80×/2.67× 且保真度损失小。

## 方法要点

1. 指出 inversion-based 编辑的**共享预算规划问题**：inversion 与 denoising 两阶段独立套缓存策略会留下"各阶段内哪里刷新、阶段间如何分配算力"的联合优化空间未解。
2. 提出 **Temporal Variation Exposure（TVE）** 替代目标：量化刷新位置之间的累计预测变分；二次 TVE 目标促进"变分暴露均衡"的刷新排布，并引导阶段级预算分配。
3. 从全计算轨迹在小校准集上估计时变分 profile，直接构造**固定刷新日程**——无需候选级 replay 或在线日程搜索，完全免训练。

## 关键结果与一句话评价

在 RF-Inversion 与 OT-RF 上分别取得 **2.80× / 2.67×** 端到端加速，相对全量推理输出的全图 LPIPS 为 **0.107 / 0.137**，效率-保真权衡优于所评估的加速基线；在 U-Net 系的 MasaCtrl 与 EDICT 上的进一步实验表明规划框架可迁移到 FLUX 之外的编辑管线；代码已开源（摘要附链接）。

一句话评价：把两阶段缓存从"各自为政"变成"一个二次规划目标统一求解"，免训练、免在线搜索就拿到接近 3× 的编辑加速。
