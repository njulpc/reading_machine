# Not All Tokens Deserve Equal Resolution: Score-Adaptive Indexing for Sparse Attention in Long-Context LLMs

- **arXiv ID**: 2612.09048
- **提交日期**: 2026-12-05（v1，abs 页 Submission history）
- **主分类**: cs.LG（长上下文稀疏注意力 / 自适应索引）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 稀疏注意力的自适应索引：不同 token 不配同等分辨率，按注意力分数自适应划分 chunk 边界（score-adaptive indexing）。
- **一句话总结**: SCALE 用 Ward 准则合并共享均值增加最小平方误差的相邻 chunk 至目标摘要数；等预算下 Top-2,048 候选召回较固定块提升 0.32-2.37 点；SCALE-64（平均 chunk 长 64）在 128K RULER 汇总精度 65.6→83.5、LongBench-v2 46.4→50.4（对 HISA-64）；128K 服务负载下匹配 DSA 的 LongBench-v2（50.4）且 TTFT 较 flat DSA 降 37.4%（20.963s→13.120s）。

## 研究背景与动机 (Background & Motivation)

- 长上下文 LLM 依赖稀疏注意力避免每层关注全历史；DSA 细粒度 token 级检索，QSA 用固定大小压缩微块评分降索引成本。
- 固定大小块的索引分辨率均一：不重要区域浪费索引预算，重要区域分辨率不足。
- 玩具示例：三摘要预算下，最小化 Key-SSE 的连续 chunk 切分（6、12 后切）把 Key-SSE 从 2.344（定长 8）降到 0.375——自适应边界显著更优。

## 核心方法与创新点 (Methodology & Innovations)

1. **自适应划分**: 按注意力分数自适应切 chunk 边界（最小化 Key-SSE）。
2. **Ward 准则合并**: 合并共享均值增加最小平方误差的相邻 chunk 至目标摘要数。
3. **等预算对比协议**: 匹配 N/8、N/32、N/64、N/128 摘要预算对比固定块（F.1 直接最终预算构造）。
4. **服务级评估**: 128K 负载 TTFT 与 DSA 对比。

## 实验设计与结果 (Experiments & Results)

- **召回**: 等 chunk 数下 Top-2,048 候选召回 +0.32-2.37 点。
- **精度**: SCALE-64 RULER 65.6→83.5、LongBench-v2 46.4→50.4。
- **延迟**: 128K TTFT 20.963→13.120s（−37.4%），精度持平 DSA。

## 局限性与未来展望 (Limitations & Future Work)

- 自适应划分的离线计算成本与在线更新频率未量化。
- 召回增益（0.32-2.37 点）在部分预算下较小，收益依赖任务结构。
- RULER gap 分析（F.2）提示候选召回与最终精度间存在方法特定损耗。

## 学术启发 (Takeaways for My Research)

1. **"索引分辨率应匹配重要性"**: 与混合精度量化"重要张量高比特"同构——索引（压缩的前端）与表示（压缩的后端）共享同一设计原则。
2. **Key-SSE 作为划分目标**是可解释、可优化的索引质量度量，优于启发式固定块。
3. 召回-精度 gap（F.2）值得深挖：索引提升为何未完全转化为精度，是稀疏注意力系统的重要诊断问题。
