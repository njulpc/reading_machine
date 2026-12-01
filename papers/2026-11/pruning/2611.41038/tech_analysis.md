# 深度技术分析：Calibrate to the Clock, Not to FLOPs: Token Reduction Schedules for Vision Transformers

- **arXiv ID**：2611.41038
- **论文标题**：Calibrate to the Clock, Not to FLOPs: Token Reduction Schedules for Vision Transformers
- **作者**：Trędowicz, Magdalena, Tabor, Jacek, Struski, Łukasz
- **领域分类**：pruning（剪枝/稀疏）
- **v1 提交时间**：2026-11-30 12:27:00 UTC，即北京时间 2026-11-30 20:27:00
- **证据范围**：arXiv 摘要页与官方 HTML 全文
- **原文链接**：https://arxiv.org/abs/2611.41038

## 1. 核心速览

- **研究主题**：面向实际时钟延迟的 ViT token 缩减日程。
- **一句话总结**：CalToR 按目标 GPU、batch size 和吞吐约束选择 token operator、位置和数量，避免 FLOPs 降低但墙钟不降。

## 2. 研究背景与动机 (Background & Motivation)

剪枝与稀疏化通过删除冗余权重、token 或注意力连接来减少参数量与计算量。非结构化稀疏压缩率高但硬件加速困难，结构化稀疏部署友好但粒度受限；如何在不重训练或低成本校准的前提下找到真正冗余的结构，并在目标延迟/精度约束下验证收益，是该方向长期存在的问题。

本文聚焦的具体问题是：面向实际时钟延迟的 ViT token 缩减日程。论文在摘要中给出的动机原文为：「Vision Transformers (ViTs) are commonly sped up by removing tokens at inference. Most methods fix the policy in advance, for example by merging a constant number of tokens per block, and ignore what the reduction costs on the target hardware. …」（arXiv 摘要原文）。围绕这一问题，本文的方法设计与实验论证见第 3、4 节。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 先测量每个 token operator 的 fixed/per-token latency cost
2. 再测量各缩减对 unreduced model prediction 的损伤
3. 用 greedy Lagrangian allocation 在时间预算内生成 schedule
4. 联合搜索 merging、pruning、proportional-probability sampling
5. 对最佳候选做 refinement，输出静态 GPU/batch 特定 schedule

## 4. 实验设计与结果 (Experiments & Results)

- GH200、batch 256、相同实测吞吐下，比 ToMe 中位高 1.05 pp top-1、比 PiToMe 高 1.70 pp
- 无需 retraining 或 finetuning
- 显式考虑小 batch 与 late block 中统计、匹配、排序和 gather 的 overhead

## 5. 局限性与未来展望 (Limitations & Future Work)

- schedule 是静态的，不能按样本动态调整
- 需要真实硬件测量，迁移成本高
- 只针对 ViT token 缩减，不覆盖 KV cache 或权重量化

## 6. 学术启发 (Takeaways for My Research)

- 压缩策略应以 wall-clock latency 而非 FLOPs 作为约束
- operator 组合的交互可能比单一 operator 更重要
- 每 GPU/batch 的离线 profile 能换取无训练收益
