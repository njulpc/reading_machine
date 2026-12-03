# PickPack: Scaling Context Extension To Millions Of Tokens With Sparse Attention

- **arXiv ID**：2612.01902
- **论文标题**：PickPack: Scaling Context Extension To Millions Of Tokens With Sparse Attention
- **作者**：Agrawal、Thaker、Ranjan 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 14:25:23 UTC，即北京时间 2026-12-01 22:25:23
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01902

## 1. 核心速览

- **研究主题**：training-free 上下文扩展到百万 token：Pack 位置映射 + Pick 动态块跳过两个可组合算子在单次 FlashAttention pass（PickPack）
- **一句话总结**：Pack 把每个 query-key 对映射到训练窗口内的相对位置（解决 OOD 位置嵌入）；Pick 用 pre-softmax logits 动态决定跳过哪些 key 块（解决二次复杂度）；50% 稀疏下 8 个 Qwen3 尺寸/长度配置中 7 个比纯 Pack 更准且快至 1.2×；对比 Qwen2.5/3.5/3.8 出厂配方，128K-1M 高 1.0-11.0 分，4M token（Qwen3.5-9B 训练窗口 16 倍）高 11.6 分

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：training-free 上下文扩展到百万 token：Pack 位置映射 + Pick 动态块跳过两个可组合算子在单次 FlashAttention pass（PickPack）。论文摘要要点如下：

> Due to a growing range of applications, long-context processing and long-form generation with AI are becoming increasingly common, particularly with the transition to agentic workloads. Agents are long-lived, continuously produce and consume streams of tokens,……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. Pack 算子：位置重映射——把任意相对位置映射回训练窗口（32K-256K）内，缓解 OOD 位置嵌入导致的注意力分布漂移
2. Pick 算子：用 pre-softmax logits 动态决定跳过哪些 key 块（BLASST 风格稀疏）
3. 两个算子可组合，单次 FlashAttention pass 完成
4. RULER 四任务子集（Qwen3 base @64K/128K）+ LOFT（Qwen3.5 @1M，27B 两 GPU）验证

## 4. 实验设计与结果 (Experiments & Results)

- 50% 稀疏：7/8 配置比纯 Pack 更准，快至 1.2×；64K 四个尺寸中三个更准，128K 与 1M 全部更准
- vs Qwen 出厂配方：128K-1M 高 1.0-11.0 分且快至 1.2×；4M token 高 11.6 分
- Qwen3.5-9B 训练窗口 16 倍的上下文（4M）仍保持优势
- 稀疏本身恢复 in-distribution 注意力分布（动机章节的实证）

## 5. 局限性与未来展望 (Limitations & Future Work)

- 位置重映射可能丢失超长距离的结构信息（映射冲突）
- 50% 稀疏比率固定，更低预算未充分验证
- 动态跳过依赖 pre-softmax logits 质量，极端情况下可能误跳
- 与出厂配方对比的公平性依赖实现细节

## 6. 学术启发 (Takeaways for My Research)

1. OOD 位置嵌入可通过映射回训练窗口缓解——context extension 的零训练方案
2. 稀疏本身有助于恢复 in-distribution 注意力（跳过 OOD 远端块）
3. Pack+Pick 两算子可组合且兼容现有 FlashAttention kernel，落地门槛低
