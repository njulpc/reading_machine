# Page Parcels: Reducing Memory Storage and Traffic Requirements for Lossless LLM Inference

- **arXiv ID**: 2612.21497
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Hardware Architecture (cs.AR)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 围绕逐位无损编解码器组织的 LLM 内存系统：固宽指数码 + 异常值流 + 变长块打包。
- **一句话总结**: Page Parcels：变长无损块把权重与 KV 内存压力降约 30%，但 1.26–1.40× 加速仍是 roofline 投影而非实测。

## 方法要点

1. 编解码器：固宽指数码 + 异常值流，符号与尾数字段不变，计算前重建原生 FP8/BF16 值，逐位无损。
2. 内存系统组织：独立可解码的变长 chunk、chunk 向量索引、跨物理帧边界打包、离线重编码权重与动态 KV 共享元数据；相比 Linearly Compressed Pages 的定长压缩槽，用变长块跨帧打包。
3. 目标只读权重与 write-once KV chunk，需 OS 与分配支持；保留原生推理算术与内核。

## 关键结果与一句话评价

4 个 LLM 上 BF16 配置净足迹为原生 70.9–71.2%，FP8 权重+BF16 KV 混合配置 84.4–88.2%；两层 DRAM 重放 BF16 流量降 24.7–28.7%；原生-A100 校准 roofline 投影 3 个模型解码提速 1.26–1.40×（作者明确这是投影而非整机实测）。

一句话评价：Page Parcels：变长无损块把权重与 KV 内存压力降约 30%，但 1.26–1.40× 加速仍是 roofline 投影而非实测。
