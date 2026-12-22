# Keep What the Answer Needs: Visual Variational Token Compression for Vision-Language Models

- **arXiv ID**: 2612.32775
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 答案感知的变分视觉 token 压缩：bits-back 视角下训练期用答案条件后验、推理期丢弃后验用先验均值。
- **一句话总结**: VIVA：训练期偷看答案的变分后验让 token 预算花在"答案需要"上，88.9% 压缩保住 98% 性能。

## 方法要点

1. 从信源编码视角重述问题：率失真下压缩器必须保留的是接收方要解码的消息——VLM 中即答案；现有压缩器"答案盲"，只靠 LM 间接梯度训练，紧预算下坍缩到冗余视觉线索。
2. 按 bits-back 编码开方：训练期用答案条件变分后验（从真值答案推断紧凑视觉分布），与图像+问题先验配对，在统一双路径似然界 + minibatch 聚合正则下耦合；KL 率仅在概率隐变量上有限。
3. 推理期丢弃后验，确定性先验均值 token 与原始视觉 token 在单一预算下经贪心覆盖选择竞争。

## 关键结果与一句话评价

LLaVA-1.5-7B、LLaVA-NeXT-7B、Qwen2.5-VL-7B 上每个预算平均得分均最高：剪 80%–88.9% 视觉 token 仍保留超过 98% 未压缩性能。

一句话评价：VIVA：训练期偷看答案的变分后验让 token 预算花在"答案需要"上，88.9% 压缩保住 98% 性能。
