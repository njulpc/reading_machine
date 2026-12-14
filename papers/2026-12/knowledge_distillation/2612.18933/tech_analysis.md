# There and Back Again: Higher-Order Bidirectional Consistency for Few-Step Flow Matching

- **arXiv ID**: 2612.18933
- **提交日期**: 2026-12-12（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-15
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 少步流匹配生成的一致性蒸馏：修正 inversion/重建时模型在"自身步到达状态"上的失配。
- **一句话总结**: JBiFM：一个 teacher-forced 高阶项治好 BiFM 的"自身状态失配"，4 步 SSIM +16.9 点、1 步 FID −7.52，是少步蒸馏的低成本升级。

## 方法要点

1. 指出 BiFM（双向流匹配）与 MeanFlow 一样只在由 ground-truth 数据构造的状态（teacher forcing）上训练，而 inversion 实际查询的是模型自己一步步走到的状态——两者失配。
2. 推导在重建状态上训练的零阶与高阶约束及其一阶形式；2D 玩具实验表明 self-forcing（完全在模型自身状态上训练）反而损害生成，而把重建状态锚回 ground-truth 数据既能改善重建又不伤生成。
3. 提出 JBiFM：仅在 BiFM 上加一个 teacher-forced 高阶项，把模型在重建状态处的瞬时速度与真实状态处对齐。

## 关键结果与一句话评价

ImageNet 256×256 上各模型尺度重建全部改善、大尺度生成也改善：4 步采样 SiT-XL/2 的 SSIM 比 BiFM 高 0.169（16.9 点）；蒸馏 SD3-Medium 时 1 步/2 步 FID 比最优学生分别降 7.52 与 4.48，且在真实图像编辑中背景保持最好。

一句话评价：JBiFM：一个 teacher-forced 高阶项治好 BiFM 的"自身状态失配"，4 步 SSIM +16.9 点、1 步 FID −7.52，是少步蒸馏的低成本升级。
