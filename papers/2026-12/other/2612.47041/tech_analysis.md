# ZeroLattice: Running a 95B Language Model at 2M Context on a Single 32 GB RTX 5090

- **arXiv ID**: 2612.47041
- **v1 提交日期**: 2026-12-28（cs.NE 主分类，交叉 cs.CL、cs.DC）
- **分析级别**: 基础分析（other，推理引擎/系统压缩）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 95B 模型在单张 32 GB 消费卡上的全量驻留推理系统——混合精度压缩与执行流水线的极限工程。
- **一句话总结**: ZeroLattice（C++20/CUDA 独立引擎）发现 MoE 权重的 4-bit 原生仍要 58 GB，且每 token 读写字节 87.7% 是非 MoE 部分，于是以混合精度压缩 + 双流执行 + 快速词表筛选 + 2-bit 稀疏 KV（hugepage/NVMe 分层）+ 压缩投机草稿与精确循环状态回滚，在 420 W 功耗锁定下把 95B 完整装进 32 GB VRAM（零权重 offload），320–333 tok/s 解码、10k tok/s prefill、2M token 单卡上下文驻留。

## 方法要点

1. **瓶颈归因**：只缩 MoE 路由权重会漏掉主因——87.7% 每 token 字节是非 MoE 部分，另有 Python 开销、KV 增长与循环状态回滚。
2. **混合精度 + 双流执行**：多种格式按张量分配，计算与数据移动双流重叠；快速词表筛选降低输出头开销。
3. **2-bit 稀疏 KV 与压缩草稿**：KV 背靠 Linux hugepage 与 NVMe 分层；压缩投机草稿配精确的循环状态回滚保证正确性。

## 关键结果与一句话评价

RTX 5090（32 GB、420 W 锁频）：320–333 tok/s 解码（1.58–1.64×）、10k tok/s prefill、1,830 tok/s 逐位精确代码编辑、2M token 驻留；AIME 2025 93.33%、LiveCodeBench v6 89.33%、SWE-bench Verified 39/50（重试后 41/50）、25 分钟 3,382 次零错误浸泡。一句话评价：系统级"非 MoE 字节才是大头"的归因值得所有 MoE 压缩工作引用；作为引擎其结论绑定特定硬件与模型，方法组件（词表筛选、KV 分层）可单独借鉴；v1.0.0 完全开源可复现。
