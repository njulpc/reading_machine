# KVBytePack: Diagnosing Byte-Level Prompt-Cache Breaks and Modeling Byte-Exact KV-Cache Compression

- **arXiv ID**: 2612.14019
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.LG
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 多轮提示缓存失效的字节级诊断与字节精确 KV 编解码
- **一句话总结**: KVBytePack：字节级诊断缓存失效+字节精确 KV 编解码器（Zstd 1.29–1.71×），自动修复 5/7 类失效。

## 方法要点

1. 诊断：jsonb 键重排、逐请求时间戳/UUID、滑动窗口位移等序列化微变会使提示缓存命中率从 75–90% 静默跌至 0%。
2. 零依赖 Python SDK/CLI/本地开发代理/CI action：定位多轮提示字节分叉的确切偏移并在请求到达模型前做确定性修复。

## 关键结果与一句话评价

字节精确 KV 张量编解码器达 Zstd 的 1.29–1.71×；内置 10 轮 agent demo 与 6 个开源 issue 合成复现覆盖全部 7 类 break code，其中 5 类被自动修复（命中率从 0.00–66.14% 恢复）。

一句话评价：KVBytePack：字节级诊断缓存失效+字节精确 KV 编解码器（Zstd 1.29–1.71×），自动修复 5/7 类失效。
