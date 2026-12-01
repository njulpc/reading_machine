# 深度技术分析：From Overhead to Memory: Consolidating Visual Evidence into Timestamps for Temporal-Aware Token Compression in Streaming Video LLMs

- **arXiv ID**：2611.41777
- **论文标题**：From Overhead to Memory: Consolidating Visual Evidence into Timestamps for Temporal-Aware Token Compression in Streaming Video LLMs
- **作者**：Li, Jiaqi, Wang, Guangming, Zheng, Shuntian 等 12 人
- **领域分类**：other（KV cache/内存压缩等其他方向）
- **v1 提交时间**：2026-11-30 18:12:27 UTC，即北京时间 2026-12-01 02:12:27
- **证据范围**：arXiv 摘要页与官方 HTML 全文
- **原文链接**：https://arxiv.org/abs/2611.41777

## 1. 核心速览

- **研究主题**：把丢弃视觉证据折叠到 timestamp 的流媒体 token 压缩。
- **一句话总结**：CoverFold 保护时间变化并折叠相似证据，TEC 再通过 frozen LLM 的 timestamp attention pathway 将丢弃细节写入 timestamp。

## 2. 研究背景与动机 (Background & Motivation)

大模型的显存与延迟瓶颈不仅来自权重，也来自 KV cache、注意力状态、token 序列和系统内存管理。围绕长上下文 KV cache 压缩、token/前缀复用、内存高效注意力与表示压缩等方向的研究，目标是在不改动权重的前提下降低推理时的内存与计算开销，其难点在于压缩信号的选择与误差在长序列上的累积控制。

本文聚焦的具体问题是：把丢弃视觉证据折叠到 timestamp 的流媒体 token 压缩。论文在摘要中给出的动机原文为：「Streaming video Large Language Models (LLMs) attend to growing visual histories, increasing Key--Value (KV) cache and per-frame attention cost with video length and threatening real-time processing. Recent video LLMs introduce textual timestamps, which improve temporal grounding but further strain the token budget. …」（arXiv 摘要原文）。围绕这一问题，本文的方法设计与实验论证见第 3、4 节。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 因果 CoverFold 保护 temporal changes
2. 选择覆盖多样视觉内容的 representative tokens
3. 把相似 discarded features 折叠进 retained tokens
4. Timestamp Evidence Consolidation 利用已有 timestamp-attention pathway 转移证据
5. 训练-free、无需额外长期 KV position

## 4. 实验设计与结果 (Experiments & Results)

- 12.5% retention 时 Charades-STA mIoU 比 NovaCov 高 9.03，达到未压缩准确率 94.7%
- 一小时视频每步额外延迟仅 6.7%；十分钟视频每帧处理加速 4.6×
- 小时级流媒体仅需 14.44 GiB GPU memory

## 5. 局限性与未来展望 (Limitations & Future Work)

- timestamp 通道的容量有限，过细证据仍可能丢失
- 额外 6.7% latency 在严格实时系统可能不可忽略
- 代码尚未在摘要时点公开

## 6. 学术启发 (Takeaways for My Research)

- 被丢弃 token 的信息可通过已有特殊 token 保存，而不必占用新 KV 位置
- 压缩应分为代表选择、折叠和细粒度救援三层
- 长视频内存预算可以来自时间文本通道
