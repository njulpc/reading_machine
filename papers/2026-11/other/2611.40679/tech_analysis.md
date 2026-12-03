# Bridging the Modality Gap in KV-Cache Communication via Visually Conditioned Planning

- **arXiv ID**：2611.40679
- **论文标题**：Bridging the Modality Gap in KV-Cache Communication via Visually Conditioned Planning
- **作者**：Li、Li、Chen 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-11-30 08:34:07 UTC，即北京时间 2026-11-30 16:34:07
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2611.40679

## 1. 核心速览

- **研究主题**：VLM→LLM KV cache 通信中的跨模态分布差距与视觉条件规划中继
- **一句话总结**：KV cache 通信在 VLM-to-LLM 场景因视觉-语言分布差距导致 cross-modal attention decay，Civil-Relay 用视觉条件下 brief planning 编码额外信息，在 4B/8B 上分别比朴素 KV projection 提升 7.21/4.82 分。

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：VLM→LLM KV cache 通信中的跨模态分布差距与视觉条件规划中继。论文摘要要点如下：

> Inter-agent communication has become a key factor for the efficiency of growing multi-agent systems. KV-cache communication has recently emerged as a promising alternative, as it avoids the computational overhead of repeated prefill and enables layer-wise info……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 发现 transferred cache 中持续存在视觉-语言分布差距，表现为 receiver query 与 sender key 不匹配导致的 cross-modal attention decay
2. 提出 Conditioned-on Visual Language Cache Relay：sender 在视觉上下文下做 brief planning 编码额外信息到 KV cache
3. 轻量 projector 把该 cache 映射到 receiver 的解码前缀

## 4. 实验设计与结果 (Experiments & Results)

- 五个多模态基准、两个模型规模（4B/8B）上 Civil-Relay 一致优于 naive KV-cache projection 与 text-to-text 通信
- 4B 提升 7.21 分、8B 提升 4.82 分

## 5. 局限性与未来展望 (Limitations & Future Work)

- 需要训练 projector 与 planning 阶段，非零成本
- 收益随规模增大而缩小（7.21→4.82）
- 只覆盖 VLM-to-LLM 单向中继
- cache relay 的长度外推未验证

## 6. 学术启发 (Takeaways for My Research)

1. KV cache 通信的失败模态是分布差距而非带宽
2. 视觉条件 planning 可以把缺失信息写回 cache
3. 跨模态 cache 中继应建模 query-key 匹配
