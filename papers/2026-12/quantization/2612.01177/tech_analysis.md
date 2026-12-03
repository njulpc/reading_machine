# QWER: Quantized Weights and Errors in Reasoning at Three Bits

- **arXiv ID**：2612.01177
- **论文标题**：QWER: Quantized Weights and Errors in Reasoning at Three Bits
- **作者**：Shin
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-12-01 07:29:24 UTC，即北京时间 2026-12-01 15:29:24
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01177

## 1. 核心速览

- **研究主题**：3bit 推理模型量化：Qwen3-4B-Thinking 经 GPTQ W3 在自身推理轨迹上校准后的精度-长度效应分解，及 Hessian 按 token 级分歧重加权的修复尝试（含阴性结果）
- **一句话总结**：AIME 2025（30 题×4 采样）精度从 77.5% 掉到 55.0%（-22.5 点，95% bootstrap 区间 10.8-35.0），平均输出长度仅 +3.1%（区间含 0），每正确答案 token 成本 +45%（几乎全部因为解题数变少）；仅用 KL 加权的单次 retry（指标与门槛预先固定）在未见问题轨迹上把对 GPTQ 的 holdout KL 降低 6.7%（全精度轨迹）/7.3%（量化轨迹），但是否恢复 AIME 精度未检验——单模型单基准的诊断性研究，诚实报告阴性与部分结果

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：3bit 推理模型量化：Qwen3-4B-Thinking 经 GPTQ W3 在自身推理轨迹上校准后的精度-长度效应分解，及 Hessian 按 token 级分歧重加权的修复尝试（含阴性结果）。论文摘要要点如下：

> Three-bit weight quantization is attractive for reasoning models, whose inference cost is dominated by long chains of thought, and recent work reports that low-bit models both lose accuracy and generate longer outputs. We examine which of these two effects dom……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 3bit GPTQ，校准数据为模型自身生成的推理轨迹（Qwen3-4B-Thinking-2507）
2. token 级分歧测量：量化模型与全精度模型在轨迹上的 KL 分歧
3. Hessian 重加权修复：第一设计失败——权重集中于约 3% 校准 token，未通过预设 holdout 测试
4. 单次 retry：纯 KL 加权，指标与 gate 在任何变体结果之前预先固定（防 p-hacking）

## 4. 实验设计与结果 (Experiments & Results)

- 精度 -22.5 点（77.5%→55.0%），长度仅 +3.1%——低 bit 损伤推理模型主要砸在精度而非长度膨胀
- 每正确答案成本 +45%（token 计），几乎全因解题率下降
- retry 的 KL 加权使 holdout KL 降 6.7%/7.3%（全精度/量化模型轨迹），均匀加权的混合轨迹无改善
- 第一设计权重集中于约 3% 校准 token——校准加权的失败模式实证

## 5. 局限性与未来展望 (Limitations & Future Work)

- 单模型（Qwen3-4B-Thinking）单基准（AIME 2025，30 题），统计功效有限
- KL 改善未验证能否恢复 AIME 精度——核心问题仍未回答
- 第一设计失败，retry 仅部分结果；混合轨迹阴性结果
- 95% bootstrap 区间宽（10.8-35.0），小样本噪声大

## 6. 学术启发 (Takeaways for My Research)

1. 低 bit 推理模型：精度崩塌（-22.5 点）而非长度膨胀（+3.1%）主导成本上升——诊断先于修复
2. 校准数据加权需防权重集中到少数 token（3% 的实证失败模式）
3. 预设指标与 gate、报告阴性与部分结果是可信的量化研究范式
