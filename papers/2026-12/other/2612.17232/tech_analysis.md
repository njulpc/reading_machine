# EfficientStream: Towards Real-Time Streaming Video Understanding on Mobile Devices

- **arXiv ID**: 2612.17232
- **提交日期**: 2026-12-11（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-14
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 移动端流式视频理解：缓存而非重建上下文、注意力层驱逐旧 chunk 到磁盘、时序监督纠偏。
- **一句话总结**: EfficientStream："存一次、驱逐可回灌、答案后延伸训练流"三件套，把流式视频 LLM 的实时性与长时记忆同时落地到手机。

## 方法要点

1. 流式视频 LLM 的三个浪费：每步重建上下文慢于实时、只留近期帧会遗忘、训练流在答案处结束导致过早/重复作答。
2. EfficientStream 把每个 chunk 只存一次并缓存上下文；混合模型只从注意力层驱逐旧 chunk（被驱逐的 KV 落盘），关于过去的问题可把 KV 回灌而无需重新编码任何帧。
3. Timing correction：把训练流延伸到答案之后、在模型自身 rollout 上训练、只重标错误答案，纠正过早与冗余作答。

## 关键结果与一句话评价

OVO-Timing F1 提升 7.8%；GPU 上缓存使 EfficientStream-0.8B 比重建上下文快 2.6× 且精度相当；iPhone 17 Pro 上直播视频一小时仅耗 8% 电量、TTFT 0.12s，确立流式视频 LLM 新的精度-延迟前沿。

一句话评价：EfficientStream："存一次、驱逐可回灌、答案后延伸训练流"三件套，把流式视频 LLM 的实时性与长时记忆同时落地到手机。
