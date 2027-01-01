# ProCal-Omni: Zero-Eviction Calibration for Duration-Driven Modality Starvation in Audio-Visual LLMs

- **arXiv ID**: 2612.48325
- **v1 提交日期**: 2026-12-30（cs.MM）
- **分析级别**: 基础分析（other，音视频 LLM token 预算/模态饥饿）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 音视频 Omni-LLM 中音频线性流与视觉帧预算上限的 token 化不对称导致"时长驱动模态饥饿"：短片段视觉淹没语音，长视频音频淹没固定视觉帧。
- **一句话总结**: ProCal-Omni 是锚定音视 token 平价的零调优、单遍、零 KV 驱逐控制器：早层用 Prefix-Split 注意力做全局少数派 logit 校准，融合 Triton 解码 + 纯 CPU 等预算帧重分配；三种骨干（Dense/Hybrid/Sparse MoE）四个基准上双向增益、平衡负载中性、prefix KV bit 级不变、GPU prefill 开销 <1.1%、30 分钟融合解码差距控制在 2.0% 内。

## 方法要点

1. **音视 token 平价锚定**：以模态 token 比例为控制变量。
2. **早层 logit 校准**：Prefix-Split 注意力做全局层少数派校准，不动 KV。
3. **CPU 帧重分配 + 融合解码**：等预算下重排视觉帧，单遍完成。

## 关键结果与一句话评价

多骨干多基准一致增益，零持久 KV VRAM 开销、prefill 开销 <1.1%。一句话评价：与 KV cache 压缩正交但同属 inference 效率家族，"零驱逐校准"思路对音视频部署很实用。
