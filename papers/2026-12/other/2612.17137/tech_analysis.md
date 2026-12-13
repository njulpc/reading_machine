# Latency Tolerant Integration of High-Bandwidth Flash for Capacity-Intensive LLM Inference on a Single GPU

- **arXiv ID**: 2612.17137
- **提交日期**: 2026-12-11（v1，abs 页 Submission history）
- **主分类**: cs.AR
- **分析日期**: 2026-12-14
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: MoE 推理的 HBF/HBM 异构内存架构：专家驻留闪存、用前迁移到 HBM。
- **一句话总结**: HBFetch：用"层间空闲 HBM 带宽"换 HBF 容量，把专家卸载的 PCIe 瓶颈变成片内迁移，7.96× 是数量级差距。

## 方法要点

1. 问题：MoE 模型所需显存可达 SOTA GPU 的 5.8×；HBF（高带宽闪存）密度是 HBM 的 16×，但读延迟高 100–1000×、带宽更低；预取虽能藏延迟，GPU 核心仍被暴露给 HBF 的低带宽。
2. HBFetch：MoE 专家存 HBF、写密集数据（如 KV cache）留 HBM，在每层使用前不久把该层选中的专家迁回 HBM，使 GPU 核心只读 HBM。
3. 关键机制：copy list 让数据依赖的迁移由 GPU 触发（不经主机）且维持 HBF 全带宽；干扰感知的内存调度最小化迁移写与核心读请求的干扰。洞察来源：MoE 解码层执行期间存在足够的 HBM 空闲带宽可用于迁移下一层专家。

## 关键结果与一句话评价

单卡可服务 5.8× 更大的模型，15–52 tokens/秒；解码吞吐相对后端预取几何平均提升 1.21×、相对朴素拷贝引擎 1.17×、相对 PCIe 专家卸载 7.96×。

一句话评价：HBFetch：用"层间空闲 HBM 带宽"换 HBF 容量，把专家卸载的 PCIe 瓶颈变成片内迁移，7.96× 是数量级差距。
