# Every Token Counts: Mass-Preserving Visual Token Compression for Video LLMs

- **arXiv ID**: 2612.10261
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.CV（视频 VLM token 压缩 / 质量保持）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 质量保持（mass-preserving）的视觉 token 压缩：被丢弃 token 的信息以"质量"形式并入保留 token，而非简单丢弃或平均合并。
- **一句话总结**: MassVID 在 Qwen2.5-VL-7B 与 Qwen3-VL-8B 上于 10%-25% 每个保留率都取得最佳平均分：仅 10% 视觉 token 时分别保持 97.6%/97.5% 原始性能；把 ToMe 的组大小（group size）从视觉编码器内部推广到 LLM 每层因果注意力的 prefill 与 decoding（MPD）。

## 研究背景与动机 (Background & Motivation)

- 视频理解中视觉输入随帧数与分辨率增长：LLaVA-Video 中 64 帧约 10,800 token，问题本身却很短；prefill 注意力随序列长度平方增长。
- 训练-free 方法按注意力分数、相似度或多样性选代表 token，并常把剩余 token 并入保留 token——但合并若不做质量补偿，信息总量不守恒。
- 丢弃即丢失：未被选中的 token 携带的证据（如一帧 299 token 只送 34 个）无法恢复。

## 核心方法与创新点 (Methodology & Innovations)

1. **质量保持压缩**: 每个 token 携带的"质量"在压缩中守恒——被删 token 的质量并入保留 token 的表示。
2. **MPD（Mass-Preserving Drop）**: 把 ToMe 的 proportional attention（组大小）带入 LLM 每层因果注意力，prefill 与 decoding 全程保持。
3. **训练-free 即插即用**: 兼容 Qwen2.5-VL-7B、Qwen3-VL-8B（32 帧设置）。

## 实验设计与结果 (Experiments & Results)

- **设置**: 四视频基准（Video-MME、EgoSchema、LongVideoBench、MVBench），32 帧。
- **核心数字**: 10%-25% 保留率下最佳平均分；10% 保留率保 97.6%（Qwen2.5-VL）/97.5%（Qwen3-VL）；R=25% 时保 99.7%（Qwen2.5-VL）。

## 局限性与未来展望 (Limitations & Future Work)

- 质量并入的具体算子（质量加权求和/归一化）与数值稳定性细节需读全文。
- 10% 以下保留率未评估，极限压缩行为未知。
- MPD 每层维护组大小的开销在超长视频上的 amortization 未报告。

## 学术启发 (Takeaways for My Research)

1. **"质量守恒"视角统一了丢弃与合并**: 丢弃=质量归零（信息损失），合并=质量重分配；显式质量跟踪让压缩可审计——对 KV cache 量化中的"重要性加权"设计有直接借鉴。
2. **把视觉编码器内的 proportional attention 推广到 LLM 全层**是简单而有效的跨层一致性设计。
3. 97.6%@10% 与 YOYO 97.5%@5%、VCompactor 96.4%@100× 共同构成视频 token 压缩的精度前沿，说明该方向正快速收敛到"无损压缩"。
