# TriSpark: A Sparse Ternary Spiking Transformer with Event-Driven Acceleration on Edge FPGAs

- **arXiv ID**：2612.01314
- **论文标题**：TriSpark: A Sparse Ternary Spiking Transformer with Event-Driven Acceleration on Edge FPGAs
- **作者**：Yang、Xiao、Li 等
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-12-01 09:03:16 UTC，即北京时间 2026-12-01 17:03:16
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01314

## 1. 核心速览

- **研究主题**：边缘 FPGA 上的稀疏三值脉冲 Transformer（TriSpark）：Q/K/V 三值脉冲化 + 块级可学习缩放 + RIA 引导 8:16 半结构化剪枝 + 事件驱动硬件架构
- **一句话总结**：三值脉冲在 Q/K/V 分支保留正负响应（克服二值脉冲表达力瓶颈），块级可学习缩放调整注意力输出幅度；RIA 引导 8:16 半结构化剪枝在 Q/K/V 与 MLP 投影层达 50% 稀疏；PYNQ-Z2 FPGA 上面积归一化能效 10.32 GOPS/W/kLUTs（ExSpike 1.46×、FireFly-T 2.8×），RIA 8:16 剪枝使单图能量比稠密权重降 25%

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：边缘 FPGA 上的稀疏三值脉冲 Transformer（TriSpark）：Q/K/V 三值脉冲化 + 块级可学习缩放 + RIA 引导 8:16 半结构化剪枝 + 事件驱动硬件架构。论文摘要要点如下：

> Spiking Transformers have shown strong potential for image classification, but their deployment on resource-constrained edge devices remains difficult due to the limited representation capability of binary spikes and the high computational cost of attention an……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. Q/K/V 分支三值脉冲（-1/0/+1）：保留正负响应，提升二值脉冲表达力
2. 块级可学习缩放因子：调整注意力输出幅度（引入后达 91.57%，+0.46%）
3. RIA 引导 8:16 半结构化剪枝：4 个 Transformer block 共 20 层 Q/K/V 与 MLP 投影层 50% 稀疏，保留重要权重
4. ExSpike 启发的事件驱动架构：非零事件检测、8:16 稀疏、支持正负脉冲计算的注意力核，把脉冲与权重稀疏转化为实测硬件加速

## 4. 实验设计与结果 (Experiments & Results)

- CIFAR-10（10,000 张 32×32 测试图）91.57% 精度
- DDR 占用 18.97→11.94 MB，cycle 数 3.31M→2.52M
- PYNQ-Z2（<100 MHz，Vivado 2022.2 RTL 实现）面积归一化能效 10.32 GOPS/W/kLUTs，1.46×/2.8× 高于 ExSpike/FireFly-T
- RIA 8:16 剪枝使单图能量比稠密降 25%，精度保持

## 5. 局限性与未来展望 (Limitations & Future Work)

- 仅 CIFAR-10 小规模图像分类验证，复杂任务未覆盖
- FPGA 特定 RTL 实现，向 ASIC/其他平台迁移需重做
- 8:16 稀疏模式依赖硬件支持，非通用
- 脉冲 Transformer 精度上限仍低于同规模 ANN

## 6. 学术启发 (Takeaways for My Research)

1. 三值脉冲比二值保留更多符号信息，且仍保持事件驱动（非零检测）的硬件优势
2. 块级可学习缩放是补三值注意力幅度损失的便宜手段（+0.46%）
3. RIA 引导半结构化剪枝在 FPGA 上可转化为实测能耗收益（-25% 单图能量）
