# 深度技术分析：CMPQ: Compensatory Quantization via Input-Aware Hessian Damping

- **arXiv ID**：2611.39190
- **论文标题**：CMPQ: Compensatory Quantization via Input-Aware Hessian Damping
- **作者**：Pan, Deng, Khvatskii, Grigorii, Huang, Xiaobao 等 7 人
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-11-29 00:49:41 UTC，即北京时间 2026-11-29 08:49:41
- **证据范围**：arXiv 摘要页与官方 HTML 全文
- **原文链接**：https://arxiv.org/abs/2611.39190

## 1. 核心速览

- **研究主题**：基于输入感知 Hessian damping 的补偿式 LLM 后训练量化。
- **一句话总结**：CMPQ 用量化链中已污染的输入信息重塑 GPTQ 曲率，把补偿预算重新投向干净输入子空间并阻断误差传播。

## 2. 研究背景与动机 (Background & Motivation)

模型量化通过把权重、激活或 KV cache 从高精度表示映射到低比特整数/低精度浮点，直接降低显存占用、带宽压力和计算成本，是大模型在有限硬件上部署的核心手段。但位宽越低，舍入误差越大，尤其在生成式长序列任务中误差会逐步累积；如何在目标硬件的真实比特-算力预算下选择量化粒度、校准方式和异常通道处理策略，仍是量化研究的核心矛盾。

本文聚焦的具体问题是：基于输入感知 Hessian damping 的补偿式 LLM 后训练量化。论文在摘要中给出的动机原文为：「As large language models (LLMs) scale, post-training weight quantization (PTQ) has become a standard tool for deploying them on commodity hardware with little loss in quality. However, existing quantization solvers such as GPTQ calibrate each weight matrix against a corrupted signal: the calibration input observed at any deep layer is the output of the cumulative quantized chain, not a clean full-precision reference. …」（arXiv 摘要原文）。围绕这一问题，本文的方法设计与实验论证见第 3、4 节。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 比较当前层量化输入与全精度输入的 divergence
2. 将污染方向视为不可靠证据并降低其曲率权重
3. 在 GPTQ 的逐列补偿框架中加入 input-aware Hessian damping
4. 保持后训练、逐层校准和逐列 rounding 的系统兼容性
5. 在 Qwen3 4B/8B/14B 上比较 GPTQ、AWQ 与 GPTAQ

## 4. 实验设计与结果 (Experiments & Results)

- 3-bit 下超过 GPTQ 并与 GPTAQ 具有竞争力
- 2-bit 下 GPTQ 与 AWQ 接近随机准确率，CMPQ 超过所有对照基线
- 收益来自对上游量化噪声传播路径的显式建模

## 5. 局限性与未来展望 (Limitations & Future Work)

- 只报告 Qwen3 家族三种尺寸，跨架构证据仍有限
- 需要估计输入 divergence，校准计算比 GPTQ 更高
- 论文未给出完全真实低位 kernel 的端到端吞吐结果

## 6. 学术启发 (Takeaways for My Research)

- PTQ 的输入分布不应被当作无污染常数
- Hessian 本身可携带上游误差证据
- 2-bit 恢复的关键可能不是更复杂码本，而是更谨慎的补偿方向
