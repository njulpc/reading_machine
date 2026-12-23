# InfoGainVLA: Maximizing Visual Information Gain through Action Guided Multi-View Sparsification

- **arXiv ID**: 2612.37219
- **提交日期**: 2026-12-22（v1，abs 页 Submission history）
- **主分类**: Robotics (cs.RO)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: VLA 推理的动作引导多视角视觉 token 稀疏化：0.725M 参数优先级器在共享预算下跨视角联合选 token。
- **一句话总结**: InfoGainVLA：把 VLA token 剪枝从"单视角相关度"升级为"跨视角信息增益最大化"，小优先级器即可。

## 方法要点

1. Action Guided Token Prioritizer（AGTP）：仅 0.725M 可训练参数，VLA 骨干冻结，跨相机视角联合排序动作相关 token，利用视角间互补信息。
2. 可微注意力门控实现软到硬对齐；以真值动作损失训练优先级器，兼顾准确动作预测与教师互补引导。
3. 共享预算机制：不同视角在同一预算下竞争，避免重复视角占用配额。

## 关键结果与一句话评价

LIBERO 上 25% token 略超稠密 OpenVLA-OFT 基线；87.5% 剪枝率保 95.9% 平均成功率、1.89× 推理加速；StarVLA-α 与 π0.5 上平均成功率与加速双第一；Franka FR3 + Jetson Thor 实测 1.87× 加速。

一句话评价：InfoGainVLA：把 VLA token 剪枝从"单视角相关度"升级为"跨视角信息增益最大化"，小优先级器即可。
