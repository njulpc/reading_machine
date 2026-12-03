# SCORE: Turning Quantization Perturbations into Multimodal Alignment Gains through Dynamic Routing

- **arXiv ID**：2612.02106
- **论文标题**：SCORE: Turning Quantization Perturbations into Multimodal Alignment Gains through Dynamic Routing
- **作者**：Yang、Tan
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-12-01 15:57:46 UTC，即北京时间 2026-12-01 23:57:46
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.02106

## 1. 核心速览

- **研究主题**：多模态对齐模型的动态混合精度路由：语义流校正驱动，把量化扰动转化为输入自适应计算灵活性（SCORE）
- **一句话总结**：现有量化忽视逐块误差累积扭曲语义流轨迹；不同块输出语义流对量化精度敏感度差异大且依赖输入，静态策略无法利用；SCORE 按查询动态选择不同位宽的逐块计算路径，位宽条件流匹配校正每块量化表示，精度约束下对齐风险优化——2-7 bit 预算下持续保持跨模态语义对齐，24 个模型-预算操作点全部最高 mR；4bit CLIP B/16 达 68.73 mR（直接量化 7.75，RepQ-ViT+QwT 59.85）

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：多模态对齐模型的动态混合精度路由：语义流校正驱动，把量化扰动转化为输入自适应计算灵活性（SCORE）。论文摘要要点如下：

> Multimodal alignment connects vision and language through shared semantic representations, providing a foundation for multimodal retrieval and understanding. Quantization offers an effective approach to deploying multimodal models under different storage and c……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 动态逐块位宽路由：按输入查询为每块选择不同位宽的计算路径
2. 位宽条件流匹配校正：blockwise semantic correction，纠正量化表示，缓解误差沿块累积与传播
3. 对齐风险优化：精度约束下显式优化跨模态对齐风险
4. 共享权重下产生更丰富语义轨迹，把量化扰动转化为输入自适应计算灵活性

## 4. 实验设计与结果 (Experiments & Results)

- 24 个模型-预算操作点全部最高 mR（多 VLM 设置）
- 4bit：CLIP B/16 68.73 mR vs 直接量化 7.75 vs RepQ-ViT+QwT 59.85——近 9 倍于直接量化
- Flickr30k 验证集检索 mR 主指标，CLIP B/32 与 B/16 两骨干
- 2-7 bit 预算范围持续保持跨模态语义对齐
- 图示：教师轨迹（蓝）、累积量化漂移（红）、校正后续（绿）的可视化分离

## 5. 局限性与未来展望 (Limitations & Future Work)

- 流匹配校正器需训练（非纯 training-free）
- 动态路由引入推理开销与系统复杂度
- 主指标为检索 mR，生成类任务未覆盖
- 校正器跨数据集/跨架构泛化未验证

## 6. 学术启发 (Takeaways for My Research)

1. 量化误差沿块累积扭曲语义轨迹——逐块校正是多模态量化的关键
2. 位宽敏感度是输入依赖的——动态路由可利用这一差异而非静态分配
3. 量化扰动可转化为计算灵活性（共享权重下的丰富轨迹），视角从“减损”转为“利用”
