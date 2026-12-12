# Ferry: Coordinated Expert Movement in Lossless Batched MoE Offloading

- **arXiv ID**: 2612.14885
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.DC
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 无损 MoE 卸载中的协同专家搬运系统
- **一句话总结**: Ferry：协同专家搬运的 MoE 卸载系统，解码吞吐较最快基线 1.18–2.95×。

## 方法要点

1. 观察：batching 对 MoE 可能适得其反——batch 内请求激活不同专家，更大 batch 需要更多专家超出 GPU 缓存与 PCIe 隐藏能力；缓存与传输单点优化互相掣肘。
2. Ferry 三组件协同：lookahead cache（衰减访问历史+下一步预测保留近期高需求专家）、window-aware prefetcher（衡量计算-传输重叠窗口）、共享 GPU 帧池+专家激活预测器。

## 关键结果与一句话评价

Switch-large-128、Qwen3-30B-A3B、Mixtral-8x7B 在 RTX 4090D/A40、batch 1–32 上解码吞吐为最快基线（vLLM/llama.cpp/DeepSpeed/MoE-Infinity/Diff-MoE）的 1.18–2.95×，TTFT 平均降低 34.0%。

一句话评价：Ferry：协同专家搬运的 MoE 卸载系统，解码吞吐较最快基线 1.18–2.95×。
