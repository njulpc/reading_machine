# SERA: Coupling Representative Selection and Budget Allocation for Video Token Compression

- **arXiv ID**：2612.01812
- **论文标题**：SERA: Coupling Representative Selection and Budget Allocation for Video Token Compression
- **作者**：Chen、Wang、Ma 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 13:43:22 UTC，即北京时间 2026-12-01 21:43:22
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01812

## 1. 核心速览

- **研究主题**：视频 token 压缩中代表选择与预算分配的耦合：共享重建准则的 State-Event Representation and Allocation（SERA）
- **一句话总结**：现有方法用分离标准选代表与分配预算，未显式考虑所选 token 保持场景上下文与时间变化的程度；SERA 对每个候选区域选使“归一化状态误差与变化加权事件误差中较大者”最小化的代表 token，区域成本指导空间划分与帧级分配——Qwen3-VL-8B 上 7 个保留率（5%-30%）全部 SOTA，32 帧 5% token 保留时保 90.5% 未压缩准确率均值

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：视频 token 压缩中代表选择与预算分配的耦合：共享重建准则的 State-Event Representation and Allocation（SERA）。论文摘要要点如下：

> Video large language models have advanced video understanding, but redundant visual tokens limit their inference efficiency. Token compression methods often select representatives and allocate budgets using separate criteria, without explicitly accounting for ……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. State-Event 双重建误差：状态=静态场景上下文保真，事件=变化加权的时间变化保真
2. min-max 代表选择：选使两种误差中较大者最小化的代表 token（鲁棒于单目标偏好）
3. 区域成本→空间划分与帧级 token 分配：共享预算下的整数分配优化
4. training-free 冻结骨干集成，32/64 帧输入

## 4. 实验设计与结果 (Experiments & Results)

- 11 个 benchmark（通用/时序/长视频）覆盖，Qwen3-VL-8B 上 7 个保留率（5%-30%）全部 SOTA
- 32 帧 5% token：平均保 90.5% 未压缩准确率，同时保持有竞争力的推理效率
- LLaVA-OneVision-7B、LLaVA-Video-7B、Qwen3.5-27B 上进一步验证跨族跨尺度有效性
- 缩放不变性：State-Event 准则可退化到纯状态准则（附录性质分析）

## 5. 局限性与未来展望 (Limitations & Future Work)

- 双误差计算开销高于单目标方法
- 变化加权超参需按视频类型调
- 仅视频模态，图像/文本未覆盖
- 长视频效率收益主要基于理论分析，实测有限

## 6. 学术启发 (Takeaways for My Research)

1. 选择与分配应共享同一重建准则——解耦标准会系统性失配
2. State-Event 双目标捕捉“静态场景+时序变化”互补信息，min-max 准则更鲁棒
3. 5% token 保 90.5% 性能：视频冗余极高，耦合设计逼近保留下限
