# RIVET: Router-Informed, Verifier-Guided Expert Tailoring for MoE Self-Speculative Decoding

- **arXiv ID**：2612.01990
- **论文标题**：RIVET: Router-Informed, Verifier-Guided Expert Tailoring for MoE Self-Speculative Decoding
- **作者**：Wang、Zhao、Mo 等
- **领域分类**：pruning（剪枝）
- **v1 提交时间**：2026-12-01 15:06:08 UTC，即北京时间 2026-12-01 23:06:08
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01990

## 1. 核心速览

- **研究主题**：MoE LLM 自推测解码的 training-free 无损稀疏草稿路径：三级决策层次——历史验证者反馈识别低影响 FFN 层、路由器统计分配逐层专家预算、路由器分数选活跃专家（RIVET）
- **一句话总结**：现有自推测解码主要针对稠密模型跳整层/模块，未利用 MoE 专家级稀疏，且 batch 增大时加速衰减；RIVET 三级决策构建训练-free 稀疏草稿路径，全目标模型按标准推测接受规则验证、保持输出分布——最高 1.55× 端到端加速（vs vanilla MoE 自回归），batch 增大时保留更大分数的 batch-1 加速

## 2. 研究背景与动机 (Background & Motivation)

模型剪枝通过移除冗余参数、专家或 token 来降低存储与算力，但在 LLM 时代面临新挑战：剪枝带来的损失往往被聚合指标掩盖，领域专门化、证据保持与任务精度之间的脱节使“剪多少、剪哪里、如何验收”成为开放问题。稀疏性还必须在真实硬件与解码流程中转化为实测收益，否则只是理论 FLOPs。

针对这一问题，本文聚焦：MoE LLM 自推测解码的 training-free 无损稀疏草稿路径：三级决策层次——历史验证者反馈识别低影响 FFN 层、路由器统计分配逐层专家预算、路由器分数选活跃专家（RIVET）。论文摘要要点如下：

> Self-speculative decoding accelerates large language model inference with a low-cost drafter derived from the target model, avoiding separate training, storage, and deployment. Existing methods mainly target dense models and skip whole layers or modules, under……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 三级决策层次：历史验证者反馈→识别低影响 FFN 层供后轮跳过；router 统计→分配逐层专家预算；router 分数→选活跃专家
2. 累计 router 质量 M(k)=Σ前 k 专家概率 与归一化 router 熵 H 描述 Top-K_T 分布离散度，驱动逐层专家预算
3. 标准推测接受规则：无损保持目标模型输出分布
4. training-free：DeepSeek-MoE-16B 与 Qwen3-30B-A3B 公开 checkpoint 直接评估，无额外训练

## 4. 实验设计与结果 (Experiments & Results)

- 最高 1.55× 端到端 wall-clock 加速（vs vanilla MoE 自回归解码）
- batch 增大时比基线保留更大分数的 batch-1 加速——批量扩展性好
- 固定预算基线：Qwen3-30B-A3B Top-4/Top-6（native Top-8）、DeepSeek-MoE-16B Top-2/Top-4（native Top-6）
- 多样生成任务端到端 wall-clock 实测（非仅理论 FLOPs）

## 5. 局限性与未来展望 (Limitations & Future Work)

- 1.55× 加速幅度中等（相对稠密模型跳层方法）
- batch 很大时加速仍衰减（未彻底解决）
- 依赖 router 质量与分布稳定性，router 退化时失效
- lossless 限定输出分布，吞吐收益随任务形态变化

## 6. 学术启发 (Takeaways for My Research)

1. MoE 自推测解码应利用专家级稀疏而非整层跳过——草稿路径可在专家粒度裁剪
2. 验证者历史反馈是后轮跳层的好信号（哪些 FFN 层影响小）
3. 逐层 router 统计驱动预算比固定 Top-K 更灵活，无损验证保证安全
