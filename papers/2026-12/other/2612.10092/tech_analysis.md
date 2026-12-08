# Tessera: Composing Structured Sparse Attention with Calibrated Coverage for Long-Context Prefilling

- **arXiv ID**: 2612.10092
- **提交日期**: 2026-12-06（v1，abs 页 Submission history）
- **主分类**: cs.CL（长上下文预填充稀疏化 / 覆盖校准）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 后训练长提示预填充的结构化稀疏：把 mask 选择形式化为分块预算覆盖问题，成本感知贪心组合结构化原语。
- **一句话总结**: Tessera 候选池含四类原语（sink/local、A-shape、vertical-slash、block-sparse，各对齐高效稀疏内核）；贪心按"覆盖/单位成本"降序加原语，探针估计覆盖 F̂ 达校准阈值 λ̂ 即停（近似保证 1−e^(−c/B)）；RULER/LongBench-64K 最强稀疏法（85.8/44.3 vs 85.0/44.0）@ 2.10× TTFT 加速，且欠覆盖率 4.6% 唯一保持在阈值内。

## 研究背景与动机 (Background & Motivation)

- FlashAttention 减内存流量不减平方算术，TTFT 随长度快增；MInference 为每头离线指派三种结构化模式之一（A-shape、vertical-slash、block-sparse）并按提示估计索引。
- 服务系统把长提示分为 query chunk 顺序处理（限激活内存、预填充与解码交错）。
- 缺口：单一结构模式浪费预算在不适配的内容上；覆盖不足的风险未校准。

## 核心方法与创新点 (Methodology & Innovations)

1. **mask 组合形式化（贡献 1）**: 分块预算覆盖 + 成本感知贪心 + (1−e^(−c/B)) 保证。
2. **结构化原语池（3.1）**: 四类原语，各对齐高效内核（Jiang et al., 2024）。
3. **校准停止（3.4）**: 阈值 λ 权衡成本与欠覆盖风险；F̂ 的乐观偏差需校准。
4. **探针覆盖估计**: P_c = softmax(Q[I_c]K_≤c⊤/√d + C)。

## 实验设计与结果 (Experiments & Results)

- **主结果**: RULER 85.8、LongBench-64K 44.3（最强稀疏）@ 2.10× TTFT。
- **欠覆盖**: 4.6%，唯一在阈值内。
- **扩展性**: 随上下文长度扩展（5.3）。

## 局限性与未来展望 (Limitations & Future Work)

- 探针 F̂ 的乐观偏差依赖校准集，分布外提示可能失准。
- 2.10× 加速低于理论上限（内核效率）。
- 四类原语之外的更细结构（如 query-specific 模式）未探索。

## 学术启发 (Takeaways for My Research)

1. **"组合优于选择"**: 不为每头选一模式，而是按覆盖增益贪心组合——稀疏化从分类问题升级为背包问题。
2. **欠覆盖率作为风险度量**（4.6% 在阈值内）是服务质量的可解释指标，比平均精度更贴近可靠性。
3. 成本感知贪心的 (1−e^(−c/B)) 次模保证让方法有理论背书，实践中应优先选择有保证的组合策略。
