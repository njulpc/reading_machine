# Deletion Tuning for JEPA World Models: Subtractive Adaptation for Robot Control

- **arXiv ID**: 2612.20225
- **提交日期**: 2026-12-13（v1，abs 页 Submission history）
- **主分类**: Robotics (cs.RO)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 机器人世界模型的纯减法适配：只学二值删除掩码、不改动预训练权重。
- **一句话总结**: Deletion Tuning：只学 MLP 升维投影上的二值掩码、不改预训练权重，4B 世界模型删 <1% 权重吃掉 FFT 96%+ 收益且遗忘更少（掩码仅 29–41 MiB）。

## 方法要点

1. 对预训练 RoboJEPA predictor（300M–4B）的 MLP 升维投影学习元素级二值掩码 {0,1}，预训练权重完全冻结，属于纯减法式适配。
2. 呈现清晰 scaling law：模型越大，held-out 适配性能越收敛到 Full Fine-Tuning（FFT），同时删除权重比例单调下降。
3. 删除位置集中在 predictor block 最后 1/3；独立种子收敛到重叠的 deleted 子网络（12.2–12.7 倍于随机概率），说明删除的是真实的"干扰回路"。

## 关键结果与一句话评价

4B 模型删除 <1% 总权重即在 LIBERO held-out 测试分裂上达到 FFT 改进的 96.7%–98.5%；压缩掩码仅 29.1–41.2 MiB；闭环 MuJoCo rollout 与 FFT 相差 ±1.0 cm 以内；源域（DROID-100）遗忘比 FFT 少 5.5×、比参数匹配 LoRA（r=16）少 3.3×；15 步目标域 rollout 误差比 4B FFT 低 14.0%。

一句话评价：Deletion Tuning：只学 MLP 升维投影上的二值掩码、不改预训练权重，4B 世界模型删 <1% 权重吃掉 FFT 96%+ 收益且遗忘更少（掩码仅 29–41 MiB）。
