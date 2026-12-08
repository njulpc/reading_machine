# UAVLM: Efficient Real-Time VLMs for UAVs through Content-Aware Token Pruning

- **arXiv ID**: 2612.09590
- **提交日期**: 2026-12-06（v1，abs 页 Submission history）
- **主分类**: cs.CV（VLM token 剪枝 / UAV 边缘部署）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 面向无人机（UAV）实时部署的内容感知视觉 token 剪枝方法 UAVLM。
- **一句话总结**: UAVLM 在 LLaVA-1.5、LLaVA-NeXT 等三个 LLaVA 变体上六基准（TextVQA、GQA、ScienceQA、MME、POPE、MME-RealWorld）评测：最多丢弃 90% 视觉 token 仍保持超 92% 基线精度，推理延迟最多降 67.2%；方法无需额外训练学习剪枝决策，也不依赖语言模型层内的部分推理过程。

## 研究背景与动机 (Background & Motivation)

- UAV 是广泛使用的自主系统，机载智能必须高效且能泛化到既有任务类别之外；VLM 把视觉编码器与 LLM 耦合，做开放词汇零样本视觉推理。
- 但多模态架构推理重且慢，阻碍在 UAV 等边缘平台的实时部署；减少视觉 token 数直接降低端到端延迟，token 剪枝成为加速 VLM 推理的主流策略。
- 现有方法要么需额外训练学习剪枝决策，要么在语言模型层内操作，使剪枝依赖部分推理过程的前置计算。

## 核心方法与创新点 (Methodology & Innovations)

1. **内容感知剪枝**: 按图像内容自适应决定剪枝比例与位置，而非固定预算。
2. **免训练决策**: 不引入额外训练阶段，避免剪枝器本身的训练成本。
3. **编码器侧操作**: 在视觉编码器侧完成剪枝决策，不依赖 LLM 层内的中间激活（规避"部分推理前置"开销）。
4. **面向 UAV 的实时目标**: 以端到端延迟为核心指标设计。

## 实验设计与结果 (Experiments & Results)

- **设置**: 六基准（TextVQA、GQA、ScienceQA、MME、POPE、MME-RealWorld）× 三 LLaVA 变体（LLaVA-1.5、LLaVA-NeXT 等）。
- **核心数字**: 最多丢弃 90% 视觉 token，保持 >92% 基线精度；推理延迟最多降 67.2%。
- **意义**: 为 UAV 实时 VLM 提供可落地的剪枝方案。

## 局限性与未来展望 (Limitations & Future Work)

- 剪枝决策的内容感知机制细节依赖全文；极端长视频/高分辨率场景的扩展未明。
- 90% 丢弃率下的 >92% 精度是平均口径，长尾任务（细粒度计数、空间关系）的退化未单独报告。
- 限于 LLaVA 系架构，向 Qwen-VL、InternVL 等含原生动态分辨率的架构迁移需适配。

## 学术启发 (Takeaways for My Research)

1. **边缘部署驱动剪枝设计**: 以延迟（而非 FLOPs/token 数）为首要指标，且决策要避开"部分推理前置"——这与 11281 的 CPU 部署实证一致：可测速度才是压缩的终判标准。
2. **90% 丢弃保持 92% 精度**再次印证 VLM 视觉 token 的高度冗余，但冗余分布随内容变化，内容感知预算是比固定预算更优的默认选择。
3. 与 VCompactor（09375）对照：剪枝保 90%+ 精度需丢 90% token，而学习压缩器 100×（99%）压缩仍保 96.4%——预算越极限，学习式压缩优势越大。
