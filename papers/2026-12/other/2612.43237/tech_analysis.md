# WIDE: In-Cache Decompression for High-Bandwidth Weight Delivery in LLM Decoding

- **arXiv ID**: 2612.43237
- **提交日期**: 2026-12-27（v1，abs 页 Submission history，2026-12-27 12:47）
- **主分类**: Hardware Architecture (cs.AR)
- **分析日期**: 2026-12-30
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要，未读全文；具体数值以摘要声明为准。

## 核心速览

- **研究主题**: AQLM 式双码本权重的缓存内解压缩引擎：把 128 bit 索引→1024 bit FP16 权重的扩展放到 LLC 存储组内的数字存算一体（DCIM）中完成。
- **一句话总结**: WIDE 让四组末级缓存 bank 在 SRAM 读接口处启动两个码字的加法并局部传播进位，三阶段 RTL 每周期持续重建 64 个 FP16 权重（2× Vortex），batch 16/1024 prompt token 下建模 decode 加速 1.70×（Llama 2 7B）/1.80×（Mistral 7B），Llama 2 每步能耗 −14.04%。

## 方法要点

1. **缓存内解压缩**: 权重扩展从矩阵引擎前移到 LLC bank，避免索引→权重的带宽瓶颈移位。
2. **行为级 SRAM 接口 + 局部进位传播**: 每个 lane 在 sense 接口处启动码字加法，进位局部传播；离线编译器配对输出行，固定路径双输出列。
3. **批大小权衡**: batch 8–16 优于 Vortex 自动调度，batch 1–7 反而落后——解压缩引擎在高带宽需求场景才有优势。

## 关键结果与一句话评价

- 64 FP16 权重/周期（2× Vortex）；batch 16 建模 decode 1.70–1.80×，能耗 −14.04%（Llama 2）。
- **一句话评价**: "把 AQLM 码本解压嵌进缓存层级"是量化权重部署的系统级原创点，但收益与 batch 强耦合，低负载场景不占优。
