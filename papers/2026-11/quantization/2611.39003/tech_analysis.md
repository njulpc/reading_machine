# 深度技术分析：PTQ-NAS-Bench: A Multi-Scheme Post-Training Quantization Benchmark for Hardware-Efficient Architecture and Scheme Co-Search

- **arXiv ID**：2611.39003
- **论文标题**：PTQ-NAS-Bench: A Multi-Scheme Post-Training Quantization Benchmark for Hardware-Efficient Architecture and Scheme Co-Search
- **作者**：Mylonas, Eleftherios, Birbas, Alexios, Kouprizas, Angelos
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-11-28 17:40:52 UTC，即北京时间 2026-11-29 01:40:52
- **证据范围**：arXiv 摘要页与官方 HTML 全文
- **原文链接**：https://arxiv.org/abs/2611.39003

## 1. 核心速览

- **研究主题**：多方案后训练量化与硬件感知架构/方案联合搜索基准。
- **一句话总结**：PTQ-NAS-Bench 为 15,625 个 NAS-Bench-201 架构提供多精度真实量化准确率，并用 PTQ-CoNAQ 给出 BitOps 约束下的参考搜索管线。

## 2. 研究背景与动机 (Background & Motivation)

模型量化通过把权重、激活或 KV cache 从高精度表示映射到低比特整数/低精度浮点，直接降低显存占用、带宽压力和计算成本，是大模型在有限硬件上部署的核心手段。但位宽越低，舍入误差越大，尤其在生成式长序列任务中误差会逐步累积；如何在目标硬件的真实比特-算力预算下选择量化粒度、校准方式和异常通道处理策略，仍是量化研究的核心矛盾。

本文聚焦的具体问题是：多方案后训练量化与硬件感知架构/方案联合搜索基准。论文在摘要中给出的动机原文为：「This paper presents PTQ-NAS-Bench, a multi-scheme Post-Training Quantization (PTQ) extension of the NAS-Bench-201 Neural Architecture Search (NAS) benchmark, and PTQ-CoNAQ, a reference BitOps-constrained architecture-scheme search pipeline with downstream hardware mapping. …」（arXiv 摘要原文）。围绕这一问题，本文的方法设计与实验论证见第 3、4 节。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 在 NAS-Bench-201 上执行 324 组 PTQ 配置扫描
2. 覆盖 8-bit、4-bit、2-bit 权重及相应激活方案
3. 记录 PTQ 后和两轮 finetuning 后的 ground-truth 准确率
4. 提出 Quantization Noise Proxy 作为零成本敏感度指标
5. 按硬件 BitOps 预算导出各方案 Top-10 架构

## 4. 实验设计与结果 (Experiments & Results)

- QNP 在 8-bit、4-bit、2-bit 权重方案下对准确率的 Spearman 相关分别为 -0.69、-0.71、-0.43
- 在 0.25 GBitOps 预算下，方案选择平均准确率 regret 为 2.44，优于随机选择的 4.98
- 作者明确指出 QNP 未优于 FP32 准确率与 BitOps 的简单组合，建立可复现基线

## 5. 局限性与未来展望 (Limitations & Future Work)

- 覆盖 CIFAR-10 小模型，不能直接推出 LLM/VLM 的结论
- 两轮 finetuning 仍不同于完整 QAT
- 硬件映射为参考管线，不等价于真实加速器实测

## 6. 学术启发 (Takeaways for My Research)

- 量化代理指标必须与真实 PTQ 准确率分开验证
- 架构搜索和量化方案选择不应独立进行
- 最昂贵但可行的方案在小预算下竟优于简单代理，值得反思 NAS 评分设计
