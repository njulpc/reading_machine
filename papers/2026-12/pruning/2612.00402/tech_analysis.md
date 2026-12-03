# MELT: Multimodal Efficient Layer Trimming without Labels

- **arXiv ID**：2612.00402
- **论文标题**：MELT: Multimodal Efficient Layer Trimming without Labels
- **作者**：Parsay、Madinei、Eckstein 等
- **领域分类**：pruning（剪枝）
- **v1 提交时间**：2026-11-30 21:36:11 UTC，即北京时间 2026-12-01 05:36:11
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00402

## 1. 核心速览

- **研究主题**：无标签多模态大模型 decoder 层剪枝与低秩修复
- **一句话总结**：MELT 通过跳过层测量后续 hidden state 漂移打分、贪心逐层剪枝并用两处低秩 adapter 修复，25% 层剪枝下 27 个基准保留 84–90% 原始性能，修复仅训练 0.5% 权重、单 GPU <1 小时。

## 2. 研究背景与动机 (Background & Motivation)

模型剪枝通过移除冗余参数、专家或 token 来降低存储与算力，但在 LLM 时代面临新挑战：剪枝带来的损失往往被聚合指标掩盖，领域专门化、证据保持与任务精度之间的脱节使“剪多少、剪哪里、如何验收”成为开放问题。稀疏性还必须在真实硬件与解码流程中转化为实测收益，否则只是理论 FLOPs。

针对这一问题，本文聚焦：无标签多模态大模型 decoder 层剪枝与低秩修复。论文摘要要点如下：

> Multimodal models keep improving, largely by growing in size. This growth puts them out of reach wherever a model has to run on local hardware, as it often must in medicine for reasons of privacy. We present MELT, a method that trims the decoder of a large mul……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 无标签层打分：跳过某层测量所有后续层 hidden state 相对原模型的漂移
2. 贪心算法逐层移除，每次移除后重新打分
3. 两阶段修复：在被移除层周围放置低秩 adapter，先对齐 hidden states 再对齐原模型输出分布
4. 同一配方同一超参适用于 vision-language、audio-language、audio-vision-language 三类模型

## 4. 实验设计与结果 (Experiments & Results)

- 25% 层剪枝下 27 个基准保留 84–90% 原始性能
- 三个模型家族上均为层选择方法中最高
- 修复仅训练约 0.5% 权重，Qwen3-VL-8B 单 GPU <1 小时
- 给输出层打分份额会损失 3.7 分（25%）与 8.0 分（35%），跳过重打分损失 8.6 分
- 与全量微调同层性能相当

## 5. 局限性与未来展望 (Limitations & Future Work)

- 修复后仍有 10–16% 性能损失
- 层移除粒度粗于通道级
- adapter 位置绑定被移除层，对新架构需重调
- 未研究剪枝对长输出的影响

## 6. 学术启发 (Takeaways for My Research)

1. hidden state 漂移是无标签层重要性的可靠信号
2. 逐层重打分是贪心剪枝的关键开销与收益来源
3. 低秩 adapter 局部修复可与全量微调相当
