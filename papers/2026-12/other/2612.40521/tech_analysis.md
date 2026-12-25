# PlateauTree: Hardware-Tile-Aligned Draft-Tree Speculative Decoding on Ascend NPUs

- **arXiv ID**: 2612.40521
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 15:51）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 昇腾 NPU 上的草稿树投机解码：均匀树扩张越过矩阵乘 tile 悬崖并触发 MoE 专家扇出，按硬件 tile 对齐构造草稿树。
- **一句话总结**: 草稿树投机解码在静态加速器图里难提速：均匀树扩张跨过 matmul tile 悬崖、触发 MoE 专家扇出；PlateauTree 按硬件 tile 对齐构造草稿树，贴合昇腾 NPU 的执行特性。

## 方法要点

1. 问题：均匀草稿树 vs 硬件 tile 边界错配；
2. 方法：hardware-tile 对齐的草稿树构造；
3. 平台：华为昇腾 NPU。

## 关键结果与一句话评价

基于摘要：较基线提速；具体倍率需查全文。一句话评价：投机解码的硬件协同设计，NPU 生态的有用工程。
