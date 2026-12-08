# Tokens in the Bank: Cumulative Deadlines and Slack Reserves for Chunked-Prefill LLM Serving

- **arXiv ID**: 2612.10091
- **提交日期**: 2026-12-06（v1，abs 页 Submission history）
- **主分类**: cs.CL（分块预填充调度 / 截止时间）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 分块预填充（chunked-prefill）服务中累计 token 截止时间 + 松弛储备（slack reservoir）的调度器 Reservoir。
- **一句话总结**: 现有 deadline 感知调度器把 chunk 大小定为"预测迭代时间贴合最早下一 token 截止时间"，但按最后发出 token 测量截止时间丢弃了先前迭代快跑的松弛，且预算精确占满使预测失准整体违约；Reservoir 用累计截止时间（首 token 后第 m 个截止于 mD，单 gap 抖动上限）+ 在线预测残差分位数储备；Qwen2.5-7B/vLLM/85% 负载：goodput 较逐 token 截止 +19.9%（较固定 chunk +28%），TTFT 达标率 69.6%→82.7%，85-100% 负载增益最大。

## 研究背景与动机 (Background & Motivation)

- 连续批处理按迭代粒度调度（Orca/vLLM）；分块预填充把长提示混入解码迭代；deadline 感知调度让迭代在最早下一 token 截止前完成（VelServe 指出其保守）。
- 两大缺陷：按最后发出 token 测截止时间，丢弃快迭代积累的松弛；预算精确占满，预测失准时整批违约、长响应尾延迟恶化。
- 等待预填充按 TTFT laxity 排序（图 1：2K/300ms、4K/800ms、16K/1,200ms）。

## 核心方法与创新点 (Methodology & Innovations)

1. **累计截止时间（3.1）**: 第 m 个 token 截止于 mD；单 gap 抖动上限；快进迭代存入松弛银行。
2. **松弛银行与储备（图 1 例子）**: 60ms 时预算 = min(下一累计截止 125ms, 抖动上限 120ms) − 10ms 储备 = 50ms chunk 可入；4ms 预测失准被吸收。
3. **在线分位数储备**: 按预测残差的在线分位数定储备大小。
4. **异构目标**: 加入/离开请求的异构截止处理。

## 实验设计与结果 (Experiments & Results)

- **goodput**: +19.9%（vs 逐 token 截止）、+28%（vs 固定 chunk）。
- **TTFT 达标率**: 69.6%→82.7%。
- **负载敏感性**: 85-100% 增益最大。

## 局限性与未来展望 (Limitations & Future Work)

- D（deadline 间隔）与抖动上限需按模型/硬件校准。
- 预测残差分位数的收敛速度（冷启动）未展开。
- 与 prefill/decode 分离架构的组合未验证。

## 学术启发 (Takeaways for My Research)

1. **"松弛银行"思想可移植到 KV 预算管理**: 快迭代省下的时间/内存应存起来补偿慢迭代，而非每步精确占满——预算管理的鲁棒性来自储备而非精确预测。
2. **违约的系统性（整批同时违约）**是 deadline 调度的隐性成本，储备设计直接针对此。
3. goodput +19.9% 再次印证：服务系统优化与模型压缩正交且量级相当。
