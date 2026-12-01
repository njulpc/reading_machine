# 深度技术分析：Beyond Pairwise Similarity: Efficient Token Compression via Spatiotemporal Basis Construction in Video Large Language Models

- **arXiv ID**：2611.41374
- **论文标题**：Beyond Pairwise Similarity: Efficient Token Compression via Spatiotemporal Basis Construction in Video Large Language Models
- **作者**：Xin, Jiale, Li, Ke, Wang, Jiayi 等 8 人
- **领域分类**：other（KV cache/内存压缩等其他方向）
- **v1 提交时间**：2026-11-30 15:15:42 UTC，即北京时间 2026-11-30 23:15:42
- **证据范围**：arXiv 摘要页与官方 HTML 全文
- **原文链接**：https://arxiv.org/abs/2611.41374

## 1. 核心速览

- **研究主题**：视频 LLM 的时空基底 token 压缩。
- **一句话总结**：MTRC 用可重建性而非 pairwise similarity 判断冗余，构造 compact spatiotemporal basis 表示视频信息。

## 2. 研究背景与动机 (Background & Motivation)

大模型的显存与延迟瓶颈不仅来自权重，也来自 KV cache、注意力状态、token 序列和系统内存管理。围绕长上下文 KV cache 压缩、token/前缀复用、内存高效注意力与表示压缩等方向的研究，目标是在不改动权重的前提下降低推理时的内存与计算开销，其难点在于压缩信号的选择与误差在长序列上的累积控制。

本文聚焦的具体问题是：视频 LLM 的时空基底 token 压缩。论文在摘要中给出的动机原文为：「Although video large language models (VLLMs) demonstrate remarkable video understanding capabilities, excessive visual tokens remain a bottleneck for long-video inference. Existing compression methods typically prune or merge visual tokens based on token similarity. …」（arXiv 摘要原文）。围绕这一问题，本文的方法设计与实验论证见第 3、4 节。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. Temporal Selection Module 用历史帧 retained tokens 重建当前帧
2. 难重建 token 加入 candidate pool
3. Spatial Filtering Module 用同帧少量 token 联合重建候选
4. 删除可被联合表示的冗余内容
5. 训练-free，适配两个 VLLM backbones

## 4. 实验设计与结果 (Experiments & Results)

- 四个 benchmark、两个 backbone 上验证有效性与泛化性
- LLaVA-OneVision 仅保留 15% visual tokens 时达到未压缩模型 100.2% 平均准确率
- LLM prefilling 加速 5.7×

## 5. 局限性与未来展望 (Limitations & Future Work)

- 重建过程增加压缩阶段计算
- 基底数量和质量依赖视频内容动态
- 只验证视频 LLM，未覆盖文本 KV cache

## 6. 学术启发 (Takeaways for My Research)

- 低相似不等于不可重建，冗余应定义为表示可达性
- 时空两个维度分别压缩比单一 pairwise merging 更合理
- 重建目标能保留信息覆盖而非仅仅保留显眼 token
