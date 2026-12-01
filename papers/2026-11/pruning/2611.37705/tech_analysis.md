# REE-BoN：沿奖励模型深度轴进行 Retrieve-Rerank

- **arXiv ID**：2611.37705
- **论文标题**：REE-BoN: Efficient Best-of-N Scoring via Depth-wise Retrieve-Rerank
- **领域分类**：pruning（动态深度 / 候选级提前退出）
- **v1 提交时间**：2026-11-27 16:27:07 UTC，即北京时间 2026-11-28 00:27:07
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含局限性和方法附录）
- **原文链接**：https://arxiv.org/abs/2611.37705

## 1. 核心速览

- **研究主题**：Best-of-N 推理中，用奖励模型浅层过滤候选、深层只精排幸存者。
- **一句话总结**：REE-BoN 在冻结 reward-model backbone 上训练轻量 exit heads，并联合搜索退出层与候选保留数，在 20 个配置上平均减少 **41%** scoring FLOPs，其中 17 个配置的选择质量下降不超过 1%。

## 2. 研究背景与动机 (Background & Motivation)

BoN 要对 N 个生成候选分别执行完整 reward model 前向，成本随 N 线性增长。中间层已经包含任务相关信息，但单次 early exit 往往难以兼顾高召回浅层过滤与高精度最终决策。

REE-BoN 把信息检索的“召回—精排”迁移到同一模型的深度轴：所有候选先共享浅层计算，随后逐阶段缩小候选 batch，深层不再为已淘汰候选计算。它不是永久删除模型层，而是按候选动态跳过后续深度。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. **轻量逐层 exit heads**：每个中间层 last-token hidden state 经 RMSNorm、两层残差 MLP 和线性输出得到标量奖励。单 head 只处理一个向量，成本低于一个 Transformer 层的 **0.1%**。
2. **冻结 backbone 的两阶段训练**：先端到端训练最终 reward head 的 RM，再完全冻结 backbone 和最终 head，只训练中间 exit heads，避免 heads 相互改变表示，也不增加超过 backbone 训练的峰值硬件需求。
3. **margin-weighted multi-response BT loss**：对 K 个响应的所有有效有序对计算 Bradley–Terry 损失，仅保留 gold margin `>tau=0.5` 的对，并以 `(g_i-g_j)^alpha`、`alpha=1.0` 加权，让浅层获得多候选、分级排序信号。
4. **多阶段深度级联**：第 s 阶段在层 `L_s` 只为上一轮幸存者打分并保留 top-`K_s`；后续层从缓存 hidden states 继续，不重算浅层。成本为各深度区间乘对应候选保留比例之和。
5. **联合优化层与保留数**：枚举满足层递增、候选数递减、最终 K=1 的配置，最大化 `Reward-lambda*C`；默认 **lambda=0.05**。从校准 N 到部署 N 通过保留比例迁移。
6. **零校准默认方案**：三阶段在 **38% / 57% / 90%** 深度，保留 **67% / 25% / 1** 个候选，为无校准场景提供固定折中。

## 4. 实验设计与结果 (Experiments & Results)

实验为五种 reward models × 两个 preference datasets × 两种 policies，共 **20 个配置、每配置 3 seeds**；最大 RM 为 4B。

- 默认 lambda=0.05 时平均节省 **41±7%** scoring FLOPs，平均质量下降 **0.34%**、中位数 0.22%；17/20 配置下降小于 1%，75% prompts 与 full-depth 选择相同。
- lambda=0.01 节省 35%，18/20 配置下降小于 1%；lambda=0.1 节省 44%，16/20 达标。lambda=0.5 虽节省 71%，平均下降 5.16%，0/20 达标，显示过激动态剪枝会损失质量。
- 在 19 个能达到近 full-RM 质量的配置中，所需计算比例一致落在 **55±7%**；固定零校准 heuristic 同样节省 41%，平均下降 0.5%，13/20 配置小于 1%。
- 相同近全深度质量下，PABEE 和 confidence gating 分别只节省 **13% / 32%**。在 cost=0.35 的紧张预算例子里，最佳单层 exit 的 gold reward 为 1.95，而级联为 **2.25**。
- 多模型早退级联相对只使用各模型最终 head，UltraFeedback 成本降低 **12–25%**，HelpSteer2 降低 **3–28%**。
- 将节省重新投入更多候选时，在 generation/scoring cost ratio=2、Qwen3-1.7B/UltraFeedback 下，原 BoN@56 预算可处理 **63** 个候选，gold reward 由 2.297 提至 **2.310**。

## 5. 局限性与未来展望 (Limitations & Future Work)

- 论文明确只验证到 **4B RM**，固定深度比例向更大模型和其他家族的迁移尚未证实。
- 只研究 Best-of-N；在线 RLHF 中偏差较大的浅层分数会参与梯度更新，不能直接假设同样安全。
- gold reward 来自 WorldPM-72B，训练标签也来自同一家族，缺乏独立人类评判，可能存在共享偏差。
- 报告的是 scoring FLOPs，不是端到端 latency/throughput；batched serving 需要 continuous batching 或跨请求流水线来处理不断缩小的候选集合。
- 仅适用于单次前向给出标量的 RM，不适用于先生成 CoT 再评分的 reasoning reward models。

## 6. 学术启发 (Takeaways for My Research)

1. 动态深度不必每样本一次退出，可以设计多阶段“召回—精排”以分离浅层高召回和深层高精度。
2. 对提前退出头，多响应 margin 排序监督比单对二元偏好更贴合浅层过滤任务。
3. FLOPs 节省与实际服务收益之间隔着 shrinking-batch 调度，后续复现必须加入真实吞吐测试。
4. 将压缩收益再投入更多候选，可把“同等质量更低成本”转化为“同等预算更高质量”。
