# JELLO: Learning to Loop Diffusion Transformers for Reward Alignment

- **arXiv ID**: 2612.09015
- **提交日期**: 2026-12-05（v1，abs 页 Submission history）
- **主分类**: cs.CV（扩散循环学习 / 奖励对齐）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 学习扩散 Transformer 的循环调度（而非手工设定），在固定推理预算下最大化奖励对齐质量。
- **一句话总结**: JELLO 在五个 latent 与 pixel-space 骨干上改进偏好分与提示跟随：Scale-RAE DiT-9.8B 上 DPG-Bench 83.85 vs Loop Guidance 82.55，且推理计算少 75%；DPG-Bench 比 Loop Guidance 高 1.30 点、计算低 4.1×；在 EAM 后应用 JELLO，五骨干上 DPG-Bench 均升且计算反降（RAEv2 82.96→84.60）；图 2(c) 显示 JELLO（单独及与 EAM、TTS 组合）位于所有 TTS 基线（Best-of-N、PSP、GLASS+FKS）与奖励对齐基线之上；另以 5× 更少计算超过每个 TTS 采样器（五骨干中四个）。

## 研究背景与动机 (Background & Motivation)

- 扩散模型靠迭代去噪超越单步生成器，正如 CoT 改善 LLM；循环 DiT 用共享权重块重复应用+每循环深度监督，使每次循环预测可用、每窗口可跑不同循环数。
- 现有循环调度（Loop Guidance、EAM）是手工或搜索得来；TTS（test-time scaling）采样器（Best-of-N、PSP、GLASS+FKS）多路径采样成本高。
- 动机：直接学习循环调度，让计算花在奖励对齐最需要的地方。

## 核心方法与创新点 (Methodology & Innovations)

1. **学习循环调度**: 学习每窗口的循环分配（细节感知），替代手工调度。
2. **质量-计算权衡**: 在 Pareto 前沿上改进（图 2c：高于所有 TTS 与奖励对齐基线）。
3. **组合性**: 与 EAM（Efficient Adjoint Matching）与 TTS 采样器组合均增益。
4. **跨空间通用**: latent 与 pixel-space 骨干均可；视频零样本迁移（图 2b）。

## 实验设计与结果 (Experiments & Results)

- **核心数字**: Scale-RAE DiT-9.8B DPG-Bench 83.85 vs 82.55（−75% 计算）；比 Loop Guidance +1.30 点、−4.1× 计算。
- **EAM 组合**: RAEv2 82.96→84.60，计算反降。
- **对比**: 五骨干中四骨干以 5× 更少计算超所有 TTS 采样器。

## 局限性与未来展望 (Limitations & Future Work)

- 学习调度的训练成本与泛化（跨提示、跨分辨率）未完全量化。
- 奖励模型依赖：DPG-Bench 对齐可能过拟合特定奖励。
- 与 JELLO 与 EAM 的最优组合顺序（先 EAM 后 JELLO）的经验性未理论化。

## 学术启发 (Takeaways for My Research)

1. **"循环数=自适应计算预算"**: 学习循环调度是 ACT（adaptive computation time）在扩散中的落地——对早退/跳跃式推理（如 10965 的终止边界）是同族思想。
2. **奖励对齐的计算效率**: 比手工基线 −75% 计算还提质，说明对齐计算严重错配，学习式分配红利大。
3. 组合性（JELLO+EAM+TTS 全胜）说明扩散加速方法的收益可叠加，值得做组合式基准。
