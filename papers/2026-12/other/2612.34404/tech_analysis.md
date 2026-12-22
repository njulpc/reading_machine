# ZipBack: Agentic LLM Serving with Lossless KV Compression and Write-Back

- **arXiv ID**: 2612.34404
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 智能体 serving 的主机 KV 层：写回 vs 写穿透的regime分析 + GPU 定长码无损压缩回写。
- **一句话总结**: ZipBack：写回比写穿透省一半主机内存，无损压缩再乘 1.4× 容量。

## 方法要点

1. 智能体每任务多次调用、每次重发增长的历史；引擎复用 KV 并在 GPU 放不下时扩展到主机内存，但主机内存也日益稀缺昂贵。
2. 回放智能体 SWE-bench trace 发现两个regime：重算regime（活跃会话工作集超 GPU+主机容量，重算严重拖累性能）与复用regime（工作集装得下只剩存取成本）；写穿透（多数引擎默认）使主机层含 GPU 层，更早进入重算regime，达同 SLO 至多需写回 2 倍主机内存。
3. ZipBack：把无损压缩集成进写回的主机 KV 层；GPU 上用定长码压缩解压，利用每次驱逐的 GPU 空闲时间并限制解压占用的 GPU 资源。

## 关键结果与一句话评价

即使带压缩，存取仍快于原生 SGLang；定长槽位让主机层多装 1.4× token；以 2–2.9× 更少主机内存满足 SLO，同时复用regime下吞吐匹配或超过写回。

一句话评价：ZipBack：写回比写穿透省一半主机内存，无损压缩再乘 1.4× 容量。
