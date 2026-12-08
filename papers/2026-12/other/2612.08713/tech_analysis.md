# QUILL: Query-Induced Readout Leverage for Long-Context Cache Eviction

- **arXiv ID**: 2612.08713
- **提交日期**: 2026-12-05（v1，abs 页 Submission history）
- **主分类**: cs.LG（KV cache 驱逐 / 长上下文）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 查询诱导的读出杠杆（Query-Induced Readout Leverage）：从注意力读出机制出发为 KV cache 驱逐打分。
- **一句话总结**: QUILL 在 RULER 64K 上以自适应头分配用一半 cache 匹配全 cache 精度，四分之一 cache 时平均保留 96.4% 全 cache 精度；统一 score-and-select 算子（预算 B、分数 s_i、池 P=S_old∪chunk）框架下，QUILL 利用"查询诱导的读出"打分，附录给出 LongBench/RULER 逐子任务分解（E.2/E.3/E.5）、跨骨干鲁棒性（E.4）与 AIME-25 数值结果（E.6）。

## 研究背景与动机 (Background & Motivation)

- KV 驱逐统一为 score-and-select：每对 i 得标量分 s_i，池超预算时触发驱逐；H2O 用累积注意力、SnapKV 用 Gumbel 正则、FastGen 按重建注意力排对、TrimKV 训练轻量保留门。
- 既有打分的共性缺陷：未显式建模"未来查询将如何使用该 KV"——读出杠杆正是该缺失量。
- 分块处理协议：chunk t+1..t+C 处理完后，保留对与 C 个新对合并为候选池。

## 核心方法与创新点 (Methodology & Innovations)

1. **读出杠杆打分（3.1）**: 注意力读出与 KV cache 的显式建模，分数来自查询诱导的读出贡献。
2. **自适应头分配**: 不同头不同预算，RULER 64K 半 cache 匹配全 cache。
3. **统一算子框架（3.2）**: score-and-select 与分块驱逐协议的清晰形式化。
4. **广泛诊断**: 逐子任务分解 + 跨骨干鲁棒性 + 统计分辨率（AIME-25）。

## 实验设计与结果 (Experiments & Results)

- **核心数字**: RULER 64K：半 cache（自适应头分配）匹配全 cache；1/4 cache 平均 96.4%。
- **分解**: LongBench 逐子任务（E.2）、RULER 逐子任务（E.3/E.5）。
- **鲁棒性**: 跨骨干（E.4）；AIME-25 数值结果（E.6）。

## 局限性与未来展望 (Limitations & Future Work)

- 读出杠杆的计算成本（相对注意力累积的额外开销）未在档案中量化。
- 半 cache 匹配全 cache 的结果依赖自适应头分配，固定分配下的收益未分离。
- 多轮对话与流式场景的驱逐一致性未覆盖。

## 学术启发 (Takeaways for My Research)

1. **"驱逐分数应对齐读出机制"**: 打分的目标不是"该 KV 多重要"而是"未来查询将如何读它"——这是 KV 压缩目标设计的精确化。
2. **自适应头分配**与混合精度量化中的 per-head 位宽分配同构，提示驱逐与量化可在头粒度联合优化。
3. 96.4%@1/4 cache 与 H2O/SnapKV 类方法的对比基准应统一在 score-and-select 框架下重测。
