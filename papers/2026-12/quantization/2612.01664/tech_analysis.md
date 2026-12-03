# BitState: Language Modeling with Binary Parameters and Discrete States

- **arXiv ID**：2612.01664
- **论文标题**：BitState: Language Modeling with Binary Parameters and Discrete States
- **作者**：Wu、Yao
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-12-01 12:15:21 UTC，即北京时间 2026-12-01 20:15:21
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01664

## 1. 核心速览

- **研究主题**：极端 1bit 语言模型：所有学习参数严格 1-bit 的自回归有限状态语言模型（BitState），前向全程纯位运算与整数算术——无浮点、无激活函数
- **一句话总结**：把信息 bit 直接当作有限离散状态上的学习离散特征：二进制 token 码本+二进制转移矩阵+有限离散记忆，线性时间处理序列；STE 端到端训练；匹配 128-Mbit 存储预算下验证 NLL 比 BitNet b1.58 低 0.14-0.24 nats、比全精度 Transformer 低 0.18-0.30 nats，估计算术能量分别省 2.7×/9.3×——建立质量-成本 Pareto 前沿

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：极端 1bit 语言模型：所有学习参数严格 1-bit 的自回归有限状态语言模型（BitState），前向全程纯位运算与整数算术——无浮点、无激活函数。论文摘要要点如下：

> How far can a language model be simplified? Low-bit language models reduce storage and computation but retain floating-point scaling or approximations to continuous nonlinearities. Departing from real-valued numerical representations, we treat information bits……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 有限状态语言模型形式化：词汇 V={1,...,V} 上的自回归序列处理，遵循自动机理论刻画
2. 二进制码本+二进制转移矩阵+有限离散记忆：每个学习参数严格 1 bit
3. 离散门控选择性状态更新：控制何时写入新信息、保留旧上下文
4. STE（straight-through estimation）端到端训练自回归目标，解决不可微问题
5. 机制分析：码本词汇结构与稀疏状态坐标上的选择性上下文保留

## 4. 实验设计与结果 (Experiments & Results)

- 匹配存储预算与数据集下，同时取得最低验证损失与最低估计算术能量（Pareto 前沿）
- 128-Mbit 预算：NLL 比 BitNet b1.58 低 0.14-0.24 nats，比全精度 Transformer 低 0.18-0.30 nats
- 算术能量：比 BitNet 省 2.7×、比全精度 Transformer 省 9.3×
- NLL 在训练上下文长度外保持稳定（至 1,024 token），离散状态泛化好

## 5. 局限性与未来展望 (Limitations & Future Work)

- 实验规模小（128-Mbit 级），向大规模 LLM 扩展的路径未验证
- 离散状态容量是硬性瓶颈，长程依赖表达受限
- STE 训练存在不稳定与梯度失配风险
- 仅语言建模任务，下游任务能力未评估

## 6. 学术启发 (Takeaways for My Research)

1. 纯离散（无浮点）语言模型是可行 Pareto 前沿——bit 直接作为可学习特征，而非数值的低位近似
2. 存储预算匹配比较（bit 数对齐）比参数数对齐更公平
3. 离散门控可实现选择性上下文保留，稀疏状态坐标承载记忆
