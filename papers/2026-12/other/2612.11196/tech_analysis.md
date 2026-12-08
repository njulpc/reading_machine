# SALT: Fail-Fast Session Admission for Prefix-Cached LLM Serving under Overload

- **arXiv ID**: 2612.11196
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.DC（前缀缓存服务 / 会话准入控制）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 前缀缓存 LLM 服务的"快速失败"（fail-fast）会话准入控制：防止瞬态过载演变为持久崩溃（metastable failure）。
- **一句话总结**: 前缀缓存让 agentic 会话便宜，但使服务节点亚稳：短过载可使 vLLM 崩溃，负载消退后缓存命中与 goodput 长期归零；会话上限防崩溃，但现有会话级控制器"停车"（park）不能准入的会话——排队模型证明停车把瞬态过载变持久积压，而拒绝（reject）把后效限于已准入会话的剩余寿命；SALT 在首个请求处 fail-fast 拒绝多余会话：过载后 goodput 较 vLLM 默认调度 +6.7×、较 Mooncake 式请求拒绝 +33%；较 CONCUR/Basin 停车，首 token 延迟目标内启动会话数 2.5-3.4×。

## 研究背景与动机 (Background & Motivation)

- CSCS Alps 超算 LLM 服务平台服务 13M 请求/1000+ 研究者；GitHub Copilot agent 轨迹一日样本：会话平均 27 次模型调用、结束上下文 77K token。
- 前缀缓存复用 KV，但 GPU 内存同时养运行请求与缓存——短过载即崩溃。
- 45 分钟运行三面板（15 分钟过载起）：默认调度器丢失缓存命中、goodput 归零且不复原；Basin 停车使过载后会话等数分钟首 token；CONCUR 阈值在上下文翻倍时抖动缓存。

## 核心方法与创新点 (Methodology & Innovations)

1. **排队模型论证**: 停车→持久积压；拒绝→后效有限（§3.3）。
2. **会话粒度 fail-fast**: 首个请求处拒绝多余会话。
3. **goodput 指标**: TTFT ≤3s 且 TPOT ≤100ms 的每秒轮次。
4. **与 Mooncake 式请求拒绝对比**: 粒度差异（会话 vs 请求）是 +33% 的来源。

## 实验设计与结果 (Experiments & Results)

- **goodput**: +6.7×（vs vLLM 默认）、+33%（vs Mooncake 拒绝）。
- **会话启动**: 2.5-3.4×（首 token 目标内，vs 停车）。
- **崩溃窗口**: 过载后默认调度 goodput 归零不复原。

## 局限性与未来展望 (Limitations & Future Work)

- fail-fast 的会话拒绝对用户体验（agent 流程中断）的影响未量化。
- 会话长度预测的准确性决定准入质量，预测器未展开。
- 与 Reservoir（10091）的 deadline 调度组合未做。

## 学术启发 (Takeaways for My Research)

1. **"亚稳失效"是前缀缓存的系统性风险**: 缓存与运行请求的内存耦合使过载后果长尾化——缓存越有效，崩溃越深；评估缓存方案必须测过载恢复。
2. **粒度决定一切**: 会话级拒绝优于请求级（+33%）与停车（2.5-3.4×）——准入控制的抽象层级应与资源占用的生命周期对齐。
3. 与 09298（内容复用）互补：缓存收益（复用）与缓存风险（亚稳）是同一枚硬币的两面，系统需同时优化。
