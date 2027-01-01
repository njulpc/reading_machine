# ResAR: Efficient Residual-Centric Inference for Spacetime Autoregressive Video Generation

- **arXiv ID**: 2612.48955
- **v1 提交日期**: 2026-12-31（cs.CV 主分类，交叉 cs.LG）
- **分析级别**: 基础分析（other，KV 压缩/注意力稀疏化）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 时空自回归视频生成（空间多尺度 + 跨 clip 时间自回归）的推理瓶颈——注意力计算集中于高分辨率后期尺度、可复用历史形成持久 KV cache；稀疏化注意力与压缩历史 KV 通常用不同代理目标优化。
- **一句话总结**: ResAR 观察：被省略注意力替换为廉价池化修正后，相关量不再是原始注意力重要性或张量重建误差，而是近似注意力算子未解释的输出残差；据此提出残差中心框架——Output-Sensitive Routing（按后修正残差风险分配 token 级注意力）+ Residual-Interaction Quantization（保留池化统计、低比特历史拟合残差 K-V 交互）；InfinityStar 上 OSR 1.86× 端到端（720p/5s），叠加 FFN FP8 达 2.01×；480p/10s 上 OSR+RIQ 1.50× 加速 + 5.74× 历史 KV 压缩，VBench 相对退化 ≤0.31%。

## 方法要点

1. **残差中心原则**：注意力分配与缓存表示共享同一"后修正输出残差"视角。
2. **OSR**：token 级注意力按残差风险代理分配。
3. **RIQ**：低比特历史拟合残差 K-V 交互，保留池化统计。

## 关键结果与一句话评价

1.86×（720p，FFN FP8 后 2.01×）；1.50× + 5.74× KV 压缩（480p/10s）；质量退化 ≤0.31%。一句话评价："池化修正后残差才是 Ground Truth"的观察统一了两个历来分开优化的问题，是残差中心设计的漂亮应用。
