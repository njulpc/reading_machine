# Distributional Fidelity Matters: Recovering Low-Bit Diffusion Generators

- **arXiv ID**: 2612.08127
- **提交日期**: 2026-11-30（v1，abs 页 Submission history；错过 2026-12-04 周五截止，随 2026-12-08 公告组首次出现在分类列表，此前历史日更分支均未覆盖）
- **主分类**: cs.CV（扩散模型量化恢复）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 低比特单步/少步扩散生成器的量化感知恢复（quantization-aware recovery），将恢复目标从逐样本回归改为分布匹配。
- **一句话总结**: DMQuant 指出输出回归目标会迫使低比特生成器逐样本复现全精度预测而导致严重质量退化，改用基于 score 的分布匹配目标后，在 PixArt-OneStep、SDXL-OneStep 与四步 SenseFlow-SD3.5-Medium 上实现激进量化下的有效恢复，例如 W2A4 把 COCO-2k FID 从 84.64 降到 52.28。

## 研究背景与动机 (Background & Motivation)

- 扩散模型即使经步数蒸馏后，内存与计算需求仍高，PTQ 与量化感知恢复是端侧部署的关键。
- 现有恢复方法（EfficientDM、BitsFusion、QVGen）用参考监督（reference supervision）做训练：以全精度输出为回归目标。
- 作者发现：从量化后的 PixArt-OneStep 出发，对相同 prompt 与噪声最小化 latent MSE（称为 Regression）会导致低比特生成器严重质量退化——逐样本对齐对低比特模型过于刚性。
- 近期后训练方法从激活均衡、低秩分解、归一化旋转码本等方向改进低精度表示，但恢复目标本身未被重新审视。

## 核心方法与创新点 (Methodology & Innovations)

1. **分布级恢复目标（4.1）**: 把低比特恢复形式化为分布匹配问题，替代僵化的样本对样本对齐。
2. **基于 score 的恢复方向（4.2）**: 用 score-based distribution matching，允许低比特生成器学习自己的噪声到图像映射，同时保持输出统计特性。
3. **沿少步轨迹恢复（4.3）**: 恢复沿蒸馏后的少步（one-step/four-step）轨迹进行，适配步数蒸馏器。
4. **与回归目标的对比分析（附录 B）**: 从频带能量（band-energy）推导角度解析为何回归目标在低比特下失效。

## 实验设计与结果 (Experiments & Results)

- **模型**: PixArt-OneStep、SDXL-OneStep、四步 SenseFlow-SD3.5-Medium；另附 FLUX.1-schnell 恢复设置（附录 C.3）。
- **核心数字**: W2A4 下 COCO-2k FID 从 84.64 降至 52.28；在 COCO 到 MJHQ 的泛化恢复上同样有效（5.2 节）。
- **消融（5.3）**: 5.3.1 对比 Regression 与 DM；5.3.2 验证无原始教师时的恢复；5.3.3 回归权重的影响。
- **量化基线**: 与 OrbitQuant 等配合（图 2 展示 W2A4 恢复结果）。

## 局限性与未来展望 (Limitations & Future Work)

- 实验限于单步/少步蒸馏扩散器，多步标准扩散器的恢复效果未验证。
- 分布匹配目标需要采样计算 score，恢复训练成本高于单次回归。
- 与不同 PTQ 基线（激活均衡、旋转码本）的组合增益未系统消融。

## 学术启发 (Takeaways for My Research)

1. **恢复目标 > 表示技巧**: 在量化恢复这一环，目标函数设计（分布匹配 vs 回归）的边际收益可能大于激活均衡/码本等表示技巧——对 LLM 量化感知微调（QAT）的目标设计是直接警示。
2. **"允许模型学自己的映射"范式**: 低比特模型不必逐样本模仿全精度行为，只需保持输出统计——这与 LLM 中"量化后行为对齐"的思路相通。
3. FID 84.64→52.28 的恢复幅度表明低比特生成器的退化主要来自目标失配而非容量不足，复现难度低于预期，适合作为小规模验证课题。
