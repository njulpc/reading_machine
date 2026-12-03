# PéPITE: Position-Preserving Image Token Exclusion for Efficient GUI Grounding

- **arXiv ID**：2612.01720
- **论文标题**：PéPITE: Position-Preserving Image Token Exclusion for Efficient GUI Grounding
- **作者**：Manevich、Sinitambirivoutin
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 12:56:41 UTC，即北京时间 2026-12-01 20:56:41
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01720

## 1. 核心速览

- **研究主题**：GUI grounding 模型的图像 token 排除：保留 2D 位置的免训练冗余评分（PéPITE），剪后图像编码一次即可跨请求缓存复用
- **一句话总结**：按视觉编码器嵌入的 mean pairwise cosine 相似度评冗余、丢弃最冗余分数 ρ；保留 token 保持原 2D 位置（不合并不重编号，保住定位所需空间身份），评分只依赖图像本身——ρ=0.5 时 7 个开源 grounding 模型中 5 个在 ScreenSpot-v2 中位数仅 -1.2 分、ScreenSpot-Pro -3.0；模拟 agent 负载吞吐 +29%（无 embedding cache）/+44%（有），KV 与 embedding cache 内存节省对 3B-9B 本地部署关键

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：GUI grounding 模型的图像 token 排除：保留 2D 位置的免训练冗余评分（PéPITE），剪后图像编码一次即可跨请求缓存复用。论文摘要要点如下：

> GUI-grounding models, which map a natural-language instruction and a screenshot to a click position, are core to computer-use agents, and image tokens account for most of their serving cost: prefill compute, KV-cache memory, and image-embedding-cache capacity.……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 冗余评分：每个图像 token 的视觉编码器嵌入与其他 token 的 mean pairwise cosine 相似度，丢弃最冗余分数 ρ
2. 位置保留：保留 token 保持原 2D 位置（不合并不重编号），保住定位任务的空间身份
3. 图像独立评分：不依赖指令，剪后图像编码一次即可跨请求缓存（区别于指令条件打分器）
4. 机制分析：Qwen3.5 混合注意力架构的递归更新门已降权高冗余 token，且剪枝不减少 grounding 目标的注意力质量

## 4. 实验设计与结果 (Experiments & Results)

- ρ=0.5：5/7 模型在 ScreenSpot-v2 中位数 -1.2 分、ScreenSpot-Pro -3.0 分；另 2 个模型严重退化并逐案给出错误分析
- 吞吐提升：模拟 agent workload 下均值 +29%（无 vLLM embedding cache）/+44%（有 cache）
- 随机剪枝同预算与降分辨率作为对照基线
- 发布 vLLM 实现与实验代码

## 5. 局限性与未来展望 (Limitations & Future Work)

- 两个模型严重退化（含 Jedi-3B 输入分辨率问题），方法并非对所有架构安全
- ρ 需按模型调，无通用最优值
- 仅 GUI grounding 任务，通用 VLM 未验证
- 评分不含指令信息，对指令强相关场景可能次优

## 6. 学术启发 (Takeaways for My Research)

1. 定位类任务必须保留 token 的空间位置身份——合并/重编号类压缩不适用
2. 图像独立评分使剪枝结果可缓存复用，对 agent 高频调用场景收益大（+44%）
3. 模型内部门控机制（Qwen3.5 递归更新门）与外部冗余评分呼应——机制分析可解释方法为何有效
