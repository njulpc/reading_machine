# Sillage: Fast Serving of Block-Diffusion Mixture-of-Experts Language Models

- **arXiv ID**: 2612.10463
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.DC（块扩散 MoE 服务系统）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 块扩散 MoE 语言模型（LLaDA 2.0/2.1）的快速服务系统 Sillage。
- **一句话总结**: 块扩散+MoE 模型（每块 token 路由到数百专家、跨多 GPU）在 AR 服务引擎上的三大浪费：每请求每步一 token 的调度模式、KV 已不变的 token 每步重算、丢弃已提交 token 导致 kernel 形状每步变化；LLaDA 2.0-mini 在 SGLang 上 batch 32→512 仅 1.7× 吞吐；Sillage 把整个去噪步（含提交决策）下沉到设备、单次 CUDA-graph replay，每请求按自身节奏推进；8×H100 离线：16B LLaDA 2.8-4.2×、100B 1.9-2.5× 于 SGLang；Poisson 在线到达下持续 2.2-7.8× 饱和请求率。

## 研究背景与动机 (Background & Motivation)

- dLLM（LLaDA 系）块扩散：一次处理一块 token + MoE 骨干；token 路由到数百专家、跨多 GPU。
- 大 batch 不再有效：batch 32→512 吞吐仅 1.7×（GSM8K，LLaDA 2.0-mini vs Ling-mini-2.0 AR）。
- 三大成本根源：AR 引擎每请求每步一 token；dLLM 路径整块每步前馈，KV 不变的 token 反复重算；丢弃提交 token 使 kernel 形状每步变化。

## 核心方法与创新点 (Methodology & Innovations)

1. **去噪步整体下沉设备**: 含提交决策的单 CUDA-graph replay。
2. **逐请求推进**: 各请求按自身去噪节奏前进，无需全局同步。
3. **消除重算**: 已稳定 token 的 KV 不再重复计算。
4. **静态 kernel 形状**: 固定张量布局规避形状变化开销。

## 实验设计与结果 (Experiments & Results)

- **离线（8×H100）**: 16B 模型 2.8-4.2×、100B 1.9-2.5×（vs SGLang）。
- **在线（Poisson）**: 2.2-7.8× 饱和请求率。
- **问题量化**: batch 16× 增长仅 1.7× 吞吐。

## 局限性与未来展望 (Limitations & Future Work)

- 仅 LLaDA 系验证，其他块扩散家族（Arriola 等）待适配。
- CUDA-graph 静态形状与动态内容（可变块数）的张力未完全解决。
- 多 GPU 专家并行与 graph replay 的组合效率未深挖。

## 学术启发 (Takeaways for My Research)

1. **"新架构需要新服务抽象"**: AR 引擎服务扩散模型是根本性错配——架构创新（块扩散）必须配套系统创新（步级 graph replay），否则 16× batch 只买来 1.7×。
2. **已稳定 token 的重复计算**是 dLLM 的结构性浪费，与 FRESH 的"缓存保鲜"互补：稳定即冻结，漂移才刷新。
3. 扩散服务系统的评估应以"饱和请求率"而非吞吐为第一指标。
