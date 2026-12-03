# Quantization Everywhere with Rotated Fourier Surrogate

- **arXiv ID**：2612.00568
- **论文标题**：Quantization Everywhere with Rotated Fourier Surrogate
- **作者**：Chen、Chen、Qu 等
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-11-30 23:48:51 UTC，即北京时间 2026-12-01 07:48:51
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00568

## 1. 核心速览

- **研究主题**：量化优化的统一梯度替代器（Rotated Fourier Surrogate 扩展 STE）
- **一句话总结**：RFS 用截断 Fourier 展开解析地反映量化算子结构，给出良态梯度与严格理论保证，在整数/浮点、权重/激活、QAT/QAD/PTQ 与 LLM/扩散/ViT/CNN 上全面超过强量化基线。

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：量化优化的统一梯度替代器（Rotated Fourier Surrogate 扩展 STE）。论文摘要要点如下：

> Quantization is essential for efficient neural network deployment, whereas its optimization overwhelmingly relies on the Straight-Through Estimator (STE). However, STE discards the structure of the quantization operator by replacing its derivative with an iden……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. STE 用 identity 替代 rounding 导数，丢弃量化结构，导致前向-反向失配
2. RFS：对量化算子做旋转后的 Fourier 展开，M+1 项截断（M=0 一阶截断已捕获主要结构），隐式微分得到解析替代梯度
3. 提供良态梯度与有利优化性质的理论保证
4. plug-and-play，优化 kernel 下开销可忽略

## 4. 实验设计与结果 (Experiments & Results)

- 覆盖整数与浮点量化、权重与激活量化、QAT/QAD/PTQ 三种范式
- 架构涵盖 LLM、diffusion language model、ViT、CNN
- 应用含生成式推荐、图像分类、预训练、推理后训练
- 在各种设置下一致提升强 SOTA 量化基线

## 5. 局限性与未来展望 (Limitations & Future Work)

- Fourier 截断引入近似误差，M 的选择需权衡
- 理论保证在特定正则性下成立
- 超大 bit-width 下替代梯度周期结构可能失真
- kernel 优化细节依赖实现

## 6. 学术启发 (Takeaways for My Research)

1. STE 的失配是结构性问题，解析替代器是原则性修复
2. 一阶截断已足够，简单性重要
3. 统一框架可同时覆盖 QAT/QAD/PTQ
