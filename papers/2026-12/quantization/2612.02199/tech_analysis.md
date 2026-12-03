# STORK: STeps Or Reduced-precision Kernels?

- **arXiv ID**：2612.02199
- **论文标题**：STORK: STeps Or Reduced-precision Kernels?
- **作者**：Sanyal、Chinchali
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-12-01 16:48:44 UTC，即北京时间 2026-12-02 00:48:44
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.02199

## 1. 核心速览

- **研究主题**：量化/剪枝/蒸馏后的近似 denoiser 是否需要自己的采样 schedule：固定算力下更多低精度步 vs 更少全精度步的等成本比较（STORK）
- **一句话总结**：证明扩散采样器精确 strided ELBO 跨步可分，推导 denoiser 扰动的精确变化，leading order 下复用 FP schedule 把 schedule 依赖部分乘以 1+CV²(√r̃)（二阶效应，对 masked diffusion LM 同样成立）；预注册实验（LLaDA-8B/PixArt-α/SDXL）显示自有 schedule、ELBO 最优 schedule、轨迹匹配 DP、联合步-精度 DP 均不优于固定手工 schedule；等 B200 建模成本下 6 个文生图骨干全部 12 种骨干-权重位宽组合中，更多 8bit 激活步胜过更少 FP16 步（KID 与 PickScore 双 decisive），MXFP4 4bit 在两个 1024px 骨干上输

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：量化/剪枝/蒸馏后的近似 denoiser 是否需要自己的采样 schedule：固定算力下更多低精度步 vs 更少全精度步的等成本比较（STORK）。论文摘要要点如下：

> A deployed diffusion model is rarely the model that was trained: quantization, pruning or distillation make it an approximate denoiser, yet it still samples on the schedule tuned for the full-precision (FP) model. We ask whether such a denoiser needs its own s……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. strided ELBO 跨步可分性分析：推导扰动 denoiser 对 bound 的精确变化
2. 1+CV²(√r̃) 定律：CV 为变异系数，r̃ 为斜率校正的扰动/FP 误差比（沿噪声轴）
3. 预注册实验协议：schedule 类型（own/ELBO-optimal/轨迹匹配 DP/联合步-精度 DP）在结果前固定
4. 等成本映射：B200 roofline 建模成本下的步数-位宽权衡

## 4. 实验设计与结果 (Experiments & Results)

- 自有 schedule/ELBO 最优/轨迹匹配 DP/联合 DP 均不优于固定手工 schedule——schedule 优化是二阶效应（阴性结果）
- 12/12 骨干-权重位宽组合：更多 8bit 激活步胜（KID 与 PickScore 双 decisive）
- MXFP4 4bit 激活在 PixArt-α 与 SDXL（两个 1024px 骨干）上输
- 8bit 优势稳健：3 个 8bit 量化器、更小预算、第二 solver、5,000 prompt FID 均成立，预算增大时收窄（声明限少步区域）
- sampling-free 预测器（前向误差表）不能预期这些结果；stock PyTorch kernel 未实现建模成本优势（roofline≠wall-clock）

## 5. 局限性与未来展望 (Limitations & Future Work)

- 8bit 优势声明限少步（few-step）区域，预算增大时收窄
- 建模成本是 roofline 而非实测延迟（wall-clock 未验证）
- MXFP4 4bit 不稳定——4bit 激活不通用
- schedule 优化无增益是阴性结果，不排除特定场景有收益

## 6. 学术启发 (Takeaways for My Research)

1. 近似 denoiser 不需要专门 schedule（二阶效应）——部署量化扩散模型可复用 FP schedule
2. 等算力下更多 8bit 步优于更少 FP16 步——8bit 激活是少步扩散的甜点
3. 前向误差表不能预测端到端采样结果；诚实区分 roofline 与 wall-clock 是可信的效率报告范式
