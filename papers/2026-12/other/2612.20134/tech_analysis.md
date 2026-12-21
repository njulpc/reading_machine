# ScaleShift: Shifting Block Scales to Accelerate Decode Attention on NVFP4 KV Caches

- **arXiv ID**: 2612.20134
- **提交日期**: 2026-12-13（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: NVFP4 KV cache 下解码注意力的瓶颈迁移与重构：FP4 原始值直入 MMA、块 scale 后移。
- **一句话总结**: ScaleShift：把去量化移出寄存器路径，NVFP4 注意力从带宽 bound 变 SM bound 再被重构提速 1.50×。

## 方法要点

1. 分析 trtllm-gen 解码注意力内核发现：NVFP4 KV cache 下注意力不再受 HBM 带宽约束（ faster 读取反而暴露 SM 瓶颈），两大瓶颈是去量化（每个 key/value 必经寄存器才能进 Tensor Core）与 running-max softmax（跨 warp 归约+反复重缩放）。
2. 把 FP4 原始 key/value 直接送入混合精度 MMA，块 scale 施加于逐块部分结果与注意力概率而非单个元素，消除寄存器中介去量化路径。
3. 用固定最大值 + 2 的幂缩放防止指数溢出，消除 running-max 更新。

## 关键结果与一句话评价

B200 上解码注意力最高 1.50× 加速（同 NVFP4 格式），达峰值内存带宽的 93%；集成进 vLLM 在 3 个模型上解码步最高 1.23×、decode-heavy 负载端到端吞吐 1.15×，精度与基线相当。

一句话评价：ScaleShift：把去量化移出寄存器路径，NVFP4 注意力从带宽 bound 变 SM bound 再被重构提速 1.50×。
