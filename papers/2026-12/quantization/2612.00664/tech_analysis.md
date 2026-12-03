# Scaling Laws for Quantized Neural Computation: Geometry, Synthesis, and Execution

- **arXiv ID**：2612.00664
- **论文标题**：Scaling Laws for Quantized Neural Computation: Geometry, Synthesis, and Execution
- **作者**：Patel、Soltanalian
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-12-01 01:18:22 UTC，即北京时间 2026-12-01 09:18:22
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00664

## 1. 核心速览

- **研究主题**：量化顺序神经计算的第一性原理缩放律（深度、库大小与位宽的联合律）
- **一句话总结**：推导分离写入在 ℓ1 下的精确 minimax 误差 Δ_a(D,M)，得到普适饱和阈值 M=2D-1；FP32 累加器进位反馈把深度斜率从 0.90 变为 0.00，给出 2^{-1.01b} 位律。

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：量化顺序神经计算的第一性原理缩放律（深度、库大小与位宽的联合律）。论文摘要要点如下：

> Empirical neural scaling laws often rely on fitted exponents, limiting prediction before costly resource sweeps. We develop a first-principles theory of quantized sequential neural computation from measurable structural profiles. We prove that marginal depth a……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 证明边际深度率与库大小率不能识别联合律
2. 用 task-quotiented shared-library reachable width 推导分离写入的精确 minimax 误差
3. clipped Cesàro 剖面给出普适饱和阈值 M=2D-1；regular variation 给出谱依赖速率与 Θ(D^{-1}) 综合
4. routed nonlinear adapters 实现任务依赖相位；exact Green 恒等式给出 write-back Θ(D) 与 exact-carry feedback Θ(1) 的全状态放大
5. FP32 累加器与进位改变深度斜率并给出位律

## 4. 实验设计与结果 (Experiments & Results)

- 冻结 ResNet-18 特征上，校准谱复现 49 个 idle-route 探针误差，中位 1.02%、最差 2.49% 相对误差
- 固定目标正交 SVD 模式下，测量剖面 pooled 中位 held-out 相对误差 0.295%，同路由幂律谱 2.008%，不同输入的资源-only 拟合至少 18.697%
- FP32 累加器进位反馈把深度斜率从 0.90 变为 0.00，位律 2^{-1.01b}
- 680 个 packed 与 64 个 active native 比较中等存储下 write-back 误差更低

## 5. 局限性与未来展望 (Limitations & Future Work)

- 理论高度特化（分离写入、ℓ1、特定库结构），对一般 LLM 层适用性未验证
- 实验主要在 ResNet-18 冻结特征
- 位律 2^{-1.01b} 的常数依赖设定
- 与实际量化硬件的对应未测

## 6. 学术启发 (Takeaways for My Research)

1. 缩放律应从操作几何、综合、任务几何与算术传输推导而非拟合指数
2. 进位反馈可根本改变深度误差累积
3. 测量剖面显著优于资源-only 拟合
