# Adaptive Token Selection via Dynamic Routing Tree for Video Large Language Models

- **arXiv ID**：2612.01154
- **论文标题**：Adaptive Token Selection via Dynamic Routing Tree for Video Large Language Models
- **作者**：Li、Wu、Wang 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 07:15:22 UTC，即北京时间 2026-12-01 15:15:22
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01154

## 1. 核心速览

- **研究主题**：Video LLM 的 training-free 自适应 token 压缩：信息密度动态路由树（DRT）+ 信息论引导自适应选择（IAS），摆脱预定全局预算约束
- **一句话总结**：现有 token 压缩受预定全局预算约束，无法适应视频内容多样性导致冗余或信息丢失；AdaInfoSelector 用自顶向下信息密度 DRT 将 token 按优先级分层，IAS 在规定信息损失容忍度内跨层动态构建紧凑代表子集，未选 token 按特征相似度合并——Qwen2.5-VL 压缩 92.2% token 仍保留 96.1% 原始性能，Qwen3-VL 减 90.3% token 保留 95.2% 相对精度

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：Video LLM 的 training-free 自适应 token 压缩：信息密度动态路由树（DRT）+ 信息论引导自适应选择（IAS），摆脱预定全局预算约束。论文摘要要点如下：

> While Video Large Language Models (Video LLMs) have demonstrated remarkable capabilities in video understanding, they face significant computational bottlenecks due to overwhelming amount of video tokens. Existing token compression methods, whether applying un……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 信息密度动态路由树（DRT）：自顶向下将视频 token 划分为优先级递降的子集，自适应捕捉关键视觉信息
2. 信息论引导自适应选择（IAS）：在信息损失容忍度约束下，跨优先级子集动态构建紧凑代表子集（受率失真理论启发）
3. 未选 token 按特征相似度合并进子集，消除时空冗余而非直接丢弃
4. training-free 框架，适配多种 Video LLM 骨干

## 4. 实验设计与结果 (Experiments & Results)

- VideoMME/MLVU/LongVideoBench/EgoSchema 四基准全面验证
- Qwen2.5-VL-7B：仅保留 7.8% 原始 token 时比 FlashVID 高 0.3 分，整体压缩 92.2% token 保 96.1% 相对性能
- Qwen3-VL：90.3% token 削减下保 95.2% 相对精度
- 长上下文评估与更多模型（Qwen2.5-VL-3B）结果一致

## 5. 局限性与未来展望 (Limitations & Future Work)

- 信息损失容忍度需人工设定，不同任务可能需不同值
- 树划分与合并计算有额外开销
- 仅视频理解任务验证，其他模态未覆盖
- 合并策略在极端压缩下仍可能丢细节

## 6. 学术启发 (Takeaways for My Research)

1. 全局固定预算 → 内容自适应预算分配是视频 token 压缩的关键改进方向
2. 信息密度是有效的 token 优先级信号，比注意力分数更贴近信息论本质
3. 未选 token 合并（而非丢弃）可在高压缩率下保住更多信息
