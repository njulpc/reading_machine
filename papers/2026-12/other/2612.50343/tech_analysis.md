# Decoupling Time and State: Non-Autonomous Semi-Linear Caching for Diffusion and Flow Transformers

- **arXiv ID**: 2612.50343
- **v1 提交日期**: 2026-12-31（cs.LG）
- **分析级别**: 基础分析（other，扩散模型特征缓存加速）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 免训练特征缓存加速扩散/流匹配 transformer 时，被跳步的真实残差对时间显式敏感，朴素空间割线外推失效。
- **一句话总结**: SemiLinearCache 把反向采样视作非自治 ODE，先用中心 ridge 外移去开环趋势（BF16 常数锚点精确复现），再用递归 rank-1 Good Broyden 更新只修正闭环 innovation，并用 ridge 投影保持率 κ² 门控；FLUX.1-dev 上每次跳过仅增 1.25 ms、零额外峰值 VRAM，一个冻结预测器跨 5 个骨干在 SD3.5-Large 上达 1.49 倍等质加速、18/18 BD 指标全胜。

## 方法要点

1. **时态-状态解耦**：中心 ridge 处理显式时间趋势，Broyden 处理闭环状态漂移。
2. **免逆矩阵递归更新**：rank-1 Good Broyden 逐批修正。
3. **κ² 门控**：只在投影保持率满足阈值时启用修正，保证外推零滞后。

## 关键结果与一句话评价

SD3.5-Large 最高 1.49× 等质加速，BD 指标 18/18 全胜，开销 1.25 ms/skip。一句话评价：把数值 ODE 工具（Broyden + ridge）系统引入特征缓存，理论动机扎实，是加速方法中方法论含量很高的一篇。
