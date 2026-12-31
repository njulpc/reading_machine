# FasterOmni: Training-Free Codec-Aware and Pipeline-Accelerated Inference for Omnimodal Video Reasoning

- **arXiv ID**: 2612.46762
- **v1 提交日期**: 2026-12-28（cs.CV 主分类，交叉 cs.MM）
- **分析级别**: 基础分析（other，全模态推理加速）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 7B–9B 全模态 LLM 在 24–32 GB 单卡上的视频推理加速——上游解码/编码与流水线瓶颈。
- **一句话总结**: FasterOmni 在压缩 GOP 域直接工作（免解码/编码），双阈值 I 帧供给门（N_min=4、N_floor=24）+ 均匀 I 帧采样（可证 minimax 最优时间覆盖）+ KL 校准的视觉 token 撤回（Qwen 第 19 层 VTW19）+ 异步预取与跨查询特征缓存，1,322 问 766 视频上端到端 3.32× 加速（后续问 5.64×）、峰值显存 −18.2%（30.05→24.58 GiB）、精度 76.85% vs 78.21%（p=0.063）。

## 方法要点

1. **Codec 域免重编码**：移除上游解码-编码全链，直接在压缩域采样关键帧；关键帧稀缺视频回退 P/B 采样并保保留下限。
2. **供给门 + minimax 采样**：解码前检查 I 帧数（N_min=4 门限、N_floor=24 地板），均匀 I 帧采样给出可证的最优最坏情况时间覆盖。
3. **KL 校准 token 撤回与流水线**：层 19 视觉 token 撤回（VTW19）、门控 seek-first 解码、PrefetchRingBuffer 异步 CPU 预取、EncoderCache 跨查询缓存。

## 关键结果与一句话评价

Video-MME/NExT-QA/MVBench（1,322 问）：3.32× 端到端（32 帧基线），后续问 5.64× @1.01 s/查询；对 OmniZip 3.61×（音频 1,190 问）；MiniCPM-o 4.5 零样本迁移 2.16×（Video-MME 2.70×）精度 77.00% vs 77.76%（p=0.295）。一句话评价：把"先解码再剪 token"的两步浪费（剪枝器仍要解码全部 32 帧）用 codec 域原生方案一举绕开，系统组合拳完整；显式统计检验（p 值）报告加分。
