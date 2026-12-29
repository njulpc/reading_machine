# CacheAdapter: Accelerating Diffusion Transformers via Step-Level Feature Distillation

- **arXiv ID**: 2612.43732
- **提交日期**: 2026-12-28（v1，abs 页 Submission history，2026-12-28 00:05）
- **主分类**: Machine Learning (cs.LG)；交叉 Artificial Intelligence (cs.AI)
- **分析日期**: 2026-12-30
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要，未读全文；具体数值以摘要声明为准。

## 核心速览

- **研究主题**: DiT 特征缓存加速的复用失配补偿：相邻去噪步的特征变化有强模式，用步级特征蒸馏训练轻量 adapter 补回被跳过步的表示。
- **一句话总结**: CacheAdapter 仅需少量文本 prompt、无需真值图像视频、每个 backbone + 缓存 schedule 一次性几 GPU 小时训练；FLUX.1-dev(12B) 上 5.82× 加速且 GenEval 61.4→64.8，推理开销仅 0.3%。

## 方法要点

1. **观察**: 连续去噪步间特征变化有强规律，可学习补偿。
2. **步级特征蒸馏**: 训练轻量 adapter 捕获被跳过时间步的特征动态，显式缓解复用失配。
3. **数据高效**: 小文本集训练、无真值生成物、一次性低成本。

## 关键结果与一句话评价

- FLUX.1-dev 5.82×、GenEval 61.4→64.8、开销 0.3%；增强多种 SOTA 缓存基线。
- **一句话评价**: "缓存 + 蒸馏补偿"是 DiT 加速的正确形态——比纯免训练缓存多 0.3% 开销换显著质量回涨，训练成本可忽略。
