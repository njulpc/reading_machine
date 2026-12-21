# DEFECT: Query-Calibrated Mixed-Precision KV Cache Compression for Long-Context LLM Serving

- **arXiv ID**: 2612.22714
- **提交日期**: 2026-12-15（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 查询校准的混精 KV 缓存压缩：pre-RoPE 二维坐标对为共同单元的码本/分配/布局/解码协同设计。
- **一句话总结**: DEFECT：按查询能量校准的 pair 级混精，7.33× 存储压缩不掉检索能力，大批量最高 1.59× 提速。

## 方法要点

1. 指出 key 误差经查询分布影响注意力分数、RoPE 把 key 维度耦合成固定二维对；以 pre-RoPE 坐标对作为码本学习、精度分配、存储布局与融合解码的共同单元。
2. 离线校准：为每个 RoPE pair 学习候选二维码本，按查询能量加权重建误差。
3. 全局分配求解器在可配置 key-cache 预算下跨全部头分配混精；运行时存 pair-major label band，在融合 Triton 注意力解码器内重建 key。

## 关键结果与一句话评价

KV cache 2.13 BPE 下存储较 BF16 降 7.33×，检索与推理任务与 2.41–4.61 BPE 的压缩基线相当；单卡 A800 大批量端到端最高 1.59× 加速；同内存预算支持更长上下文。

一句话评价：DEFECT：按查询能量校准的 pair 级混精，7.33× 存储压缩不掉检索能力，大批量最高 1.59× 提速。
