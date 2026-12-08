# Center-Based Predictive Information for Pruning and Explainability of Mamba-Based EEG Classifiers: A Case Study on Depression Detection

- **arXiv ID**: 2612.10062
- **提交日期**: 2026-12-06（v1，abs 页 Submission history）
- **主分类**: cs.LG（剪枝准则 / Mamba 可解释性）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 提出 Center-Based Predictive Information（CBPI）——有界、方向性、免训练的层表示预测目标度量，用于引导 Mamba 脑电分类器的层 wise 剪枝，并用 Integrated Gradients 解释剪枝后模型。
- **一句话总结**: 在两个抑郁检测队列（Mumtaz 58 人、TDBRAIN 345 人）上，CBPI 引导剪枝在 MambaVision-T 上移除 76%/65% 参数、推理加速 2.1×/1.55× 且受试者级 AUC 保持或升高；本已紧凑的 EEGMamba 仅失 8%/24% 参数且性能基本不变；剪枝后 EEGMamba 的 IG 地形图与原模型几乎一致（Pearson r≥0.993）。

## 研究背景与动机 (Background & Motivation)

- 剪枝需决定"剪哪里"：幅度剪枝简单但与任务预测力脱节；面向 Mamba 架构的层重要性度量缺乏。
- EEG 抑郁检测是安全攸关医疗场景：剪枝不仅要保精度，还要保解释一致性（临床可信度）。
- CBPI 的动机：用一个有界、方向性、免训练的度量直接衡量"该层表示对目标的预测力"。

## 核心方法与创新点 (Methodology & Innovations)

1. **CBPI 度量**: 有界、方向性（directional）、免训练，量化每层表示预测目标的好坏。
2. **层 wise 剪枝引导**: 按 CBPI 排序决定剪枝层与比例，与幅度剪枝、随机剪枝对照。
3. **解释一致性审计**: Integrated Gradients 地形图对比剪枝前后，验证生物标志模式（MDD 相关后部模式）保持。

## 实验设计与结果 (Experiments & Results)

- **MambaVision-T**: Mumtaz 队列移除 76% 参数、加速 2.1×，TDBRAIN 移除 65%、加速 1.55×，AUC 保持或更高。
- **EEGMamba**: 仅失 8%/24% 参数（本已紧凑），性能基本不变。
- **可解释性**: IG 地形图 Pearson r≥0.993，保留 MDD 相关后部模式。

## 局限性与未来展望 (Limitations & Future Work)

- 限于两个 EEG 队列与两种 Mamba 变体，跨架构（Transformer 混合）泛化未验证。
- CBPI 的方向性度量与幅度剪枝的差距在更大模型上的稳定性未知。
- 医疗部署的监管路径（剪枝后模型再认证）未讨论。

## 学术启发 (Takeaways for My Research)

1. **"预测信息"类剪枝准则适合免训练场景**: CBPI 无需训练即可度量层重要性，比幅度剪枝更贴近任务——对 LLM 层剪枝（layer pruning/dropping）有直接借鉴。
2. **剪枝的可解释性审计是医疗场景刚需**: Pearson r≥0.993 的 IG 一致性给出量化口径，任何安全攸关领域的压缩都应附带"解释保持"指标。
3. Mamba 的剪枝空间（SSM 状态 vs 投影）与 Transformer 不同，CBPI 的层 wise 粒度是合理的首步。
