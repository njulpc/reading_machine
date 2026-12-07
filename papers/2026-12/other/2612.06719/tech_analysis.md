# KANRoute: Learned Adaptive Expert Routing for Energy-Efficient Mixture-of-Experts Language Models

- **arXiv ID**: 2612.06719
- **提交日期**: 2026-12-04（v1）
- **主分类**: cs.LG（MoE 自适应路由 / 条件计算）
- **分析日期**: 2026-12-08

## 核心速览

- **研究主题**: 冻结 MoE 模型上加一个学习的早停路由器（top-p），按 token 动态决定用几个专家，目标是省解码能耗。
- **一句话总结**: KANRoute 用 KAN 层学习修正冻结路由器的打分，替代不可靠的原生概率 top-p 早停：Qwen3-30B-A3B 上按 5% 困惑度插值，平均每 token 用 6.15/8 个专家（最佳免训练基线 7.24），A100 上 Qwen3-30B-A3B/Gemma-4-26B-A4B/ERNIE-4.5-21B-A3B 分别最多移除 23%/36%/50% 专家、省 13.6%/19.6%/32.0% 解码能耗；Jetson AGX Orin 上 ~2% 困惑度增量省 12.0%/11.3%（bs=1）与 23.1%/13.4%（大批次）每 token 能耗。

## 研究背景与动机 (Background & Motivation)

- MoE 每 token 只激活部分参数，但激活数固定（如 Qwen1.5-MoE-A2.7B 每 token 跑 4/60 专家，Qwen3-30B-A3B 跑 8/128）。在 A100 bs=8 上，每少用一个路由专家每 token 省 7–8% 解码能耗（4 专家 vs 8 专家近乎腰斩能耗）。
- 免训练早停按路由器自身概率 top-p 截断，但作者证明**原生路由器概率是糟糕的停止信号**。
- 训练式方法（如 Ada-K）学独立分配器预测每 token 专家数，但不动路由器本身的打分。

## 核心方法与创新点 (Methodology & Innovations)

1. **路由器 retrofit**：冻结 MoE，只训练一个小的 KAN（Kolmogorov-Arnold Network）修正层作用于路由器打分。
2. **两版本**：KANRoute-v1 在全部专家分数上的稠密 KAN 层；KANRoute-v2 稀疏 KAN，只用每个专家自身分数 + 原生 top-k 专家的概率份额。
3. **早停信号**：修正后的分数做 top-p 早停；学习修正把"原生概率不可靠"问题转化为"教一个轻量层识别何时可以停"。
4. **能耗导向评估**：以困惑度增量为预算约束，测每 token 解码能耗（A100 + Jetson AGX Orin 两平台、多 batch size）。

## 实验设计与结果 (Experiments & Results)

- **数字**：Qwen3-30B-A3B @5% ppl：6.15/8 专家（最佳免训练 7.24）；三模型专家移除最多 23%/36%/50%，能耗节省最多 13.6%/19.6%/32.0%（A100）。Jetson AGX Orin @~2% ppl：Qwen1.5-MoE-A2.7B 与 OLMoE-1B-7B 每 token 能耗省 12.0%/11.3%（bs=1）、23.1%/13.4%（大批次）。

## 局限性与未来展望 (Limitations & Future Work)

- 困惑度是代理指标——早停对下游任务（推理、代码、长上下文）的非均匀影响未测。
- KAN 修正层只利用了路由分数，未利用 token 内容表示（content-aware 扩展留空）。
- 训练需要教师模型 forward 的能耗数据或至少困惑度标注，标注成本随覆盖域增长。
- 与其他压缩（KV cache 量化、专家级蒸馏）的组合未探索。

## 学术启发 (Takeaways for My Research)

1. **"原生置信度不可靠"是自适应计算的普遍坑**：路由概率、注意力权重、模型置信度都不等于"可以少算"的可靠信号——学习一个轻量修正层（而不是直接用阈值）是通用解法。
2. **以能耗为优化目标**比以 FLOPs/专家数为目标更贴近部署现实（张量核利用率、内存带宽都折进能耗）。
3. KAN 作为轻量修正头的选择值得注意：单变量样条结构在小数据修正任务上比 MLP 更不易过拟合。
