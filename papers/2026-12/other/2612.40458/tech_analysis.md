# Rivus: Out of HBM? Serving Infinite Remote CPU KV Cache at Local GPU Speed

- **arXiv ID**: 2612.40458
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 15:12）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: KV 缓存分层卸载：把溢出 HBM 的 KV 缓存放到远端 CPU 内存并以近 GPU 速度服务。
- **一句话总结**: Rivus 用消除 PagedAttention 造成的 RDMA 传输碎片化等三项数据面技术，让远端 CPU KV 缓存以接近本地 GPU 速度服务，实现"无限"KV 缓存。

## 方法要点

1. 数据面三能力：RDMA 碎片消除为核心；
2. 目标：远端 CPU KV 缓存≈本地 GPU 速度；
3. 系统型工作，非算法压缩。

## 关键结果与一句话评价

基于摘要：远端缓存接近本地速度；量化数字需查全文。一句话评价：KV 缓存系统层工作，与量化压缩互补（缓存越大、量化压力越小）。
