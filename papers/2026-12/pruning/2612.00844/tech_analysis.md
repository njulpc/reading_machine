# StandIn: Restoring Position and Attention Mass in Training-Free Visual Token Pruning

- **arXiv ID**：2612.00844
- **论文标题**：StandIn: Restoring Position and Attention Mass in Training-Free Visual Token Pruning
- **作者**：Guo、Pi
- **领域分类**：pruning（剪枝）
- **v1 提交时间**：2026-12-01 03:27:18 UTC，即北京时间 2026-12-01 11:27:18
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00844

## 1. 核心速览

- **研究主题**：训练-free 视觉 token 剪枝的位置与注意力质量恢复（log-mass logit bias）
- **一句话总结**：剪枝使 LLaVA-1.5-7B 首层对视觉的注意力从 62% 跌到 26%，StandIn 让保留 token 保持原位置并通过 log-mass logit bias 继承被替代 token 的注意力质量，64 token 下保留 98.1% 全模型性能（基线 96.4%），1.94× 加速。

## 2. 研究背景与动机 (Background & Motivation)

模型剪枝通过移除冗余参数、专家或 token 来降低存储与算力，但在 LLM 时代面临新挑战：剪枝带来的损失往往被聚合指标掩盖，领域专门化、证据保持与任务精度之间的脱节使“剪多少、剪哪里、如何验收”成为开放问题。稀疏性还必须在真实硬件与解码流程中转化为实测收益，否则只是理论 FLOPs。

针对这一问题，本文聚焦：训练-free 视觉 token 剪枝的位置与注意力质量恢复（log-mass logit bias）。论文摘要要点如下：

> Multimodal large language models (MLLMs) spend most of their inference cost on visual tokens, and training-free visual token pruning has become a standard remedy. Existing methods focus on which tokens to keep, then pass them to the language model as if nothin……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 指出剪枝的两个副作用：保留 token 失去原位置、被移除 token 带走 softmax 份额
2. 恢复保留 token 的原始 position id
3. log-mass logit bias：每个保留 token 按其所代表 token 数继承注意力质量，在 100 张无标签图像上无标签校准
4. coverage-based selection 选择保留 token
5. 与 fused attention kernel 兼容、训练-free

## 4. 实验设计与结果 (Experiments & Results)

- LLaVA-1.5-7B/13B 在每个 token 预算下平均保留最佳
- 64 token 时保留 98.1%（基线 96.4%/96.8%），1.94–1.97× 加速
- 其位置与 bias 改动迁移到 Qwen2.5-VL-7B 的 AnchorPrune，平均保留提升最多 1.7 分

## 5. 局限性与未来展望 (Limitations & Future Work)

- 校准集仅 100 张图像，domain 变化敏感
- coverage-based selection 依赖聚类质量
- 只验证 LLaVA/Qwen-VL 系列
- 深层累积的位置失真未分析

## 6. 学术启发 (Takeaways for My Research)

1. 剪枝评估要看注意力质量守恒而非仅内容保留
2. 位置 id 是免费的恢复手段
3. log-mass bias 可无标签校准
