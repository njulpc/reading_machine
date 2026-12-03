# Less Random, More Incoherent: Greedy Hadamard Alignment for LLM Quantization

- **arXiv ID**：2612.01389
- **论文标题**：Less Random, More Incoherent: Greedy Hadamard Alignment for LLM Quantization
- **作者**：Ye、Wu、Wang 等
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-12-01 09:35:35 UTC，即北京时间 2026-12-01 17:35:35
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01389

## 1. 核心速览

- **研究主题**：LLM 量化 Hadamard 预处理的数据驱动改进：从校准数据贪心构建符号-置换预处理器（GHA），替代随机符号翻转的 Randomized Hadamard Transform
- **一句话总结**：RHT 的随机符号翻转不利用目标数据分布信息；GHA 用池化代表激活（channel-wise median）、平坦目标上的贪心搜索、固定目标后解析最优的对齐步骤构建 signed-permutation 预处理器——对方向对齐且跨校准源稳定的激活最有效；KV cache 量化增益最强、hidden states 中等、推理开销几乎为零

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：LLM 量化 Hadamard 预处理的数据驱动改进：从校准数据贪心构建符号-置换预处理器（GHA），替代随机符号翻转的 Randomized Hadamard Transform。论文摘要要点如下：

> Hadamard preprocessing is widely used in large language model (LLM) quantization to reduce activation coherence and suppress peaks. Existing methods typically rely on random sign flips before the Hadamard transform, which do not use information from the target……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 池化代表激活：用 channel-wise median 从校准数据汇总代表性激活向量
2. 平坦目标贪心搜索：在归一化 Hadamard 矩阵 H（H^T H=I，H_ij∈{±1/√d}）下贪心寻找使变换后分布最平坦的符号目标
3. 解析对齐：目标固定后对齐步骤解析最优（无迭代求解）
4. 迁移性研究：逐层 mean pairwise cosine similarity 分析单一共享 GHA 预处理器跨 LLM 激活迁移的条件

## 4. 实验设计与结果 (Experiments & Results)

- Llama-2-7B layer 5 head 0 pre-RoPE Key 分布：GHA（channel-wise median 校准）产生比原始张量与代表性 RHT 抽样明显更平坦的分布
- 量化后模型质量优于随机 Hadamard 基线：KV cache 量化增益最强，hidden states 中等
- 逐层余弦相似度分析揭示迁移条件：激活方向跨校准源对齐且稳定时收益最大
- 推理期计算开销极小（signed-permutation 预处理器一次构建）

## 5. 局限性与未来展望 (Limitations & Future Work)

- 激活方向不对齐或跨校准源不稳定时收益显著缩小
- 贪心搜索可能陷入局部最优（非凸问题）
- 单一共享预处理器的迁移条件苛刻，per-layer 构建增加校准成本
- 增益幅度依赖量化位宽与任务

## 6. 学术启发 (Takeaways for My Research)

1. 随机旋转 → 数据驱动对齐是免训练改进 Hadamard 预处理的有效方向
2. 激活方向稳定性决定预处理器可迁移性——逐层 cosine 分析是便宜的诊断
3. KV cache 是 Hadamard 对齐收益最大的场景（pre-RoPE Key 分布峰值最尖锐）
