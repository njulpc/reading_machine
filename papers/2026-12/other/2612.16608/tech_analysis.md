# GeoFocus: Reallocating Visual Tokens to Where MLLMs Look for Training-Free Ultra-High-Resolution Remote Sensing VQA

- **arXiv ID**: 2612.16608
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 训练-free 的 UHR 遥感 VQA token 重分配：把固定预算移向模型注视处。
- **一句话总结**: GeoFocus：把"注意力即注视"用于预算再分配，训练-free 即插即用提升 UHR 遥感问答。

## 方法要点

1. 先行研究：MLLM 已大致知道证据位置，但 attention sink 掩盖信号（原始注意力仅 1.6% 问题在证据处峰值，相对注意力 55.5%）。
2. sink 抑制相对注意力 ÷ 问题无关默认注意力，中层平均成注视图。
3. 保上下文聚焦形变（focus warping）把预算连续地让给注视区且保持全场景与物体顺序；场景锚定原生 zoom 把原生细节锚回聚焦视图，置信度仲裁两者答案。

## 关键结果与一句话评价

四个 UHR 遥感基准上取得对比方法中的领先平均精度，并泛化提升多种 MLLM。

一句话评价：GeoFocus：把"注意力即注视"用于预算再分配，训练-free 即插即用提升 UHR 遥感问答。
