# Elastic Unified-Memory Co-Packing: Bidirectional KV-Sandbox Slab Swapping and Lifecycle-Aware Admission for Local AI Agent Fleets

- **arXiv ID**: 2612.47674
- **v1 提交日期**: 2026-12-30（cs.DC）
- **分析级别**: 基础分析（other，统一内存 KV 缓存管理）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: DGX Spark（121 GiB 统一内存）类单节点工作站上 LLM 与大量有状态 Agent 沙箱共置时的内存分配僵化问题。
- **一句话总结**: 前作 CoPack-Agents v0.0.1 的固定 KV/沙箱边界使 N=96 时 KV 命中率从 70.1% 跌到 28.7% 而沙箱 RAM 闲置；CoPack v0.0.2 用 mmap/munmap 弹性 KV slab（shrink-before-grow 守恒、DRAM 双向流动）、退出 Agent 的 KV 主动回收 + 无锁 slab 压缩 + write-on-evict 磁盘溢出、分层驱逐（Tier-1 low_queue / Tier-2 auto_belady）与 OpenAI 兼容代理 copackd，在无需内核补丁或 vLLM 分叉（TP=1）的条件下统一调度 KV 缓存与沙箱内存。

## 方法要点

1. **弹性 slab 双向迁移**：OS mmap/munmap 在 KV 缓存与沙箱 cgroup 间搬运物理 DRAM。
2. **生命周期感知回收**：退出 Agent 的 KV 块主动回收、无锁压缩、绕过 page-cache 的独占磁盘溢出。
3. **分层驱逐 + 代理层准入控制**：tier 特化策略 + copackd 默认原生优先级直通。

## 关键结果与一句话评价

动机数据具体（70.1%→28.7% 的命中率塌陷），v0.0.2 的四机制设计完整；摘要未列出 v0.0.2 的最终收益数字（证据边界：摘要截断处未含结果段）。一句话评价：统一内存机器上"KV 与沙箱内存同属一个池"的洞察正确，工程方案务实。
