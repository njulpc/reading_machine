# Wav2Nano: A 157 KB Distilled Speech Model for On-Device Vocal Affect Estimation

- **arXiv ID**：2612.00324
- **论文标题**：Wav2Nano: A 157 KB Distilled Speech Model for On-Device Vocal Affect Estimation
- **作者**：Ahamed
- **领域分类**：knowledge_distillation（知识蒸馏）
- **v1 提交时间**：2026-11-30 20:35:21 UTC，即北京时间 2026-12-01 04:35:21
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.00324

## 1. 核心速览

- **研究主题**：端侧语音情感估计的 157KB 蒸馏微型模型（WavLM→depthwise 卷积学生）
- **一句话总结**：Wav2Nano 以 157 KB、约 1/10000 参数量蒸馏 WavLM，10 秒语音 0.840 GFLOPs（WavLM 360.624），M3 CPU 单线程 19.52 ms 推理，CREMA-D 子集上 happy/angry 排序 AUC 从 0.40 提升到 0.707。

## 2. 研究背景与动机 (Background & Motivation)

知识蒸馏把大模型（教师）的能力迁移到小模型（学生），是“用训练换部署成本”的代表性压缩范式。LLM 时代的蒸馏从静态标签匹配走向 on-policy 轨迹监督，但教师与学生分布不一致、多教师冲突、学生既有能力退化、黑盒奖励注入等问题随之凸显；蒸馏目标、轨迹选择与监督粒度成为新的研究焦点。

针对这一问题，本文聚焦：端侧语音情感估计的 157KB 蒸馏微型模型（WavLM→depthwise 卷积学生）。论文摘要要点如下：

> I distilled Wav2Nano, a 157 KB speech model with roughly 10,000 times fewer parameters than its WavLM teacher, to estimate vocal affect on iPhone and Android. The model scores how energized, assertive, and positive or negative a voice sounds. For ten seconds o……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 学生用 depthwise-separable 卷积（通道分别滤波再 1×1 混合）替代 WavLM 的 24 层 Transformer
2. 教师用 WavLM 提取学习特征（log-mel 帧→均值与离散度 64 pooled values）预测 arousal/dominance/valence
3. 保持架构不变，通过修订训练目标与损失权重解决 happy/angry 混淆

## 4. 实验设计与结果 (Experiments & Results)

- 157 KB 参数，约 WavLM 的 1/10000
- 10 秒语音 0.840 GFLOPs vs WavLM 360.624、Wav2Small 1.564
- M3 CPU 单线程中位延迟 19.52 ms vs Wav2Small 35.15 ms
- 14 说话人 CREMA-D 子集上 happy>angry 排序 AUC 0.40→0.707，推理成本不变
- 训练数据 CREMA-D+LibriSpeech+FSD50K+FMA

## 5. 局限性与未来展望 (Limitations & Future Work)

- CREMA-D 子集仅 14 说话人，规模小
- valence/arousal/dominance 三维度，未覆盖更细情感
- 教师特征为 pooled 统计，时序信息丢失
- 首个学生失败案例显示目标设计敏感

## 6. 学术启发 (Takeaways for My Research)

1. 极端参数压缩下训练目标比架构更关键
2. depthwise 卷积是端侧音频的高效替代
3. pooled 教师特征是低成本蒸馏目标
