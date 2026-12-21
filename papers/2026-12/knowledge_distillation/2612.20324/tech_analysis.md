# Why Use Rollouts Only Once? Encore: Efficient On-Policy Distillation with Anchored Rollout Reuse

- **arXiv ID**: 2612.20324
- **提交日期**: 2026-12-13（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: on-policy 蒸馏的 rollout 复用加速：PPO 式重要性比裁剪支持每批 2–8 遍复用。
- **一句话总结**: Encore：rollout 不必只用一次——重要性裁剪下 2–8 遍复用最高 4.4× 提速且不损精度，机理是 OPD 梯度跨批余弦 0.98。

## 方法要点

1. 指出 OPD 每批 rollout 只采样一次、只训练一次，采样与教师打分占训练时间大头；Encore 以 PPO 式重要性比裁剪（anchor 到采样时的学生）允许每批复用 2–8 遍。
2. 机理分析：OPD 梯度跨批高度一致（训练初始余弦 0.98，且全程远高于 RL），因此同一批再训练一遍相当于换一批的大部分工作。
3. 对照发现：RLVR 中跨批梯度一致性缺失，Encore 损失单遍训练一半以上收益；朴素重复标准更新会导致响应长度漂移、精度退化（overshoot）。

## 关键结果与一句话评价

2 个 1.7B 学生、OPD 及其多个变体上，2–8 遍复用最高 4.4× 提速且在 3 个数学基准上与单遍精度持平；RLVR 中复用收益减半以上。

一句话评价：Encore：rollout 不必只用一次——重要性裁剪下 2–8 遍复用最高 4.4× 提速且不损精度，机理是 OPD 梯度跨批余弦 0.98。
