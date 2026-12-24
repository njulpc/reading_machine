# Reading More from the Kept Tokens: Receiver-Side Adaptation for Visual Token Compression

- **arXiv ID**: 2612.38367
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 13:27）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: 视觉 token 压缩的接收端适配（完整性偏置）。
- **一句话总结**: 发现视觉 token 压缩损失中存在跨压缩器共享的"完整性偏置"——接收端把压缩视图当完整输入读；训练 0.07% 参数的 LoRA 适配器使随机压缩视图上的预测与冻结模型一致，即可训掉这部分共享损失。

## 方法要点

1. 固定压缩器、只换接收端的受控实验，分离选择器侧与接收端侧损失；
2. 归因完整性偏置：接收端忽视间接证据、把未见当不存在；
3. Compression-Aware Invariance Tuning：0.07% LoRA 对齐压缩/完整视图预测。

## 关键结果与一句话评价

0.07% 参数开销训掉跨压缩器共享损失。证据边界：基于摘要，逐压缩器数值表需查全文。
