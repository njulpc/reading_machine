# HoltSeer: Exponential Smoothing for Robust Cache-then-Forecast in Highly Accelerated Diffusion Sampling

- **arXiv ID**: 2612.34558
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 扩散特征演化的 Holt 指数平滑预测：level-trend 状态 + 趋势缩放外推，高加速比下更稳的 cache-then-forecast。
- **一句话总结**: HoltSeer：把百年老统计方法（Holt 平滑）搬进扩散特征预测，大间隔下保真度更好。

## 方法要点

1. 特征缓存免训练加速扩散；cache-then-forecast 预测特征时间演化，但高加速比下计算特征稀疏，插值步预测对局部建模误差越来越敏感。
2. HoltSeer：受 Holt 指数平滑启发的 level-trend 状态——level 汇总近期缓存特征、trend 跟踪局部方向变化、趋势缩放系数控制外推。
3. 通过有界递归预测序列 + 周期性全网络求值实现；预测特征与计算特征进入同一状态更新。

## 关键结果与一句话评价

FLUX.1-dev、Qwen-Image、Wan2.1：大缓存间隔下参考保真度优于所评估缓存基线，同时保持有竞争力的延迟。

一句话评价：HoltSeer：把百年老统计方法（Holt 平滑）搬进扩散特征预测，大间隔下保真度更好。
