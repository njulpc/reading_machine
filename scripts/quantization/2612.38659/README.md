# TRPQuant（arXiv:2612.38659）复现

## 论文

TRPQuant: Token Rearrangement and Channel Pruning for Quantizing Large Vision-Language Models
（v1 提交 2026-12-23，cs.CV）

## 复现内容

严格按论文第 4 节实现三个核心组件，并在 Qwen3-0.6B 上以假量化真实执行：

1. **ACI（活跃通道识别，Phase-1）**：校准集前向收集逐层激活，按 top-ρ 通道能量集中度
   筛出稀疏 token，取其在各通道上的最大平方能量，选 top-ρ 通道为固定活跃通道集 𝒜（式 3-4）。
   默认 ρ=0.05。
2. **TR（Token Rearrangement，Phase-2）**：推理时按活跃通道能量占比 r_i 以阈值
   r_D=0.75 / r_S=0.98 把 token 分为 Dense / Intermediate / Sparse 三组。
3. **CP（Channel Pruning）+ 分支量化**：Sparse token 只在活跃子空间计算
   （误差上界 √(1−r_S)·||X||·||W_Ā||，式 8）；Intermediate token 分解为活跃子空间 +
   非活跃残差双分支求和（式 12）。权重 per-output-channel、激活 per-token 对称量化。

**与论文的偏差（如实声明）**：论文中两个分支各配一个 FlatQuant 式可学习变换
P₁（全空间）/ P₂（子空间），本复现取 P₁=P₂=I，对应论文消融中去掉变换的基线设定，
用于隔离验证 TR/CP 路由机制本身；论文的端到端增益依赖可学习变换与 VLM 双峰
token 分布，见"结果与限制"。

## 运行

```bash
/usr/bin/python3 demo.py        # 约 2 分钟（CPU）
```

依赖：`torch 2.8.0 + transformers 4.57.6`（本机 /usr/bin/python3，CPU），
Qwen3-0.6B 权重已在 HuggingFace 缓存，无需外网。

## 实际运行结果（2026-12-25，Qwen3-0.6B，CPU）

FP32 参考困惑度 34.49（内置 8 句评估语料，逐句 teacher-forcing）。

| 设定 | 基线（无 TR/CP） | TRPQuant 路由 | 相对变化 |
|---|---|---|---|
| W4A4 | 2,809,393 | 1,277,159 | −54.5%（两者皆崩溃） |
| W4A8 | 85.40 | 87.88 | +2.9% |
| W3A3 | 9,414,335 | 32,497,834 | +245%（两者皆崩溃） |

W4A4 逐层输出 NMSE（112 层，校准语料）：基线均值 0.2343 / TRPQuant 0.2220（−5.3%）。
token 分组占比（W4A8）：dense 89.6% / intermediate 5.7% / sparse 4.7%。

## 结果解读与限制

- **机制验证通过**：ACI/TR/CP 全链路在真实模型上可运行；稀疏 token 的通道剪枝
  误差被理论界约束；TR 路由把逐层量化 NMSE 降低约 5%。
- **端到端增益未复现**：论文的 W3A3 大幅领先依赖两个前提——(1) VLM 中视觉 token
  大面积稀疏（文本型 Qwen3-0.6B 上 sparse 组仅 0.7-4.7%）；(2) 可学习变换 P₁/P₂
  平滑异常通道（无变换时 W4A4 基线与论文的 SmoothQuant 一样崩溃，见原文表 2）。
  本复现的 P=I 设定如实暴露了这两点依赖。
- 假量化说明：CPU 上权重/激活数值被真实约束到量化网格后参与计算，与 packed-int
  kernel 数值等价；显存/带宽节省按解析方式估计（W4：权重 4×）。

## 文件

- `demo.py` — 完整复现脚本（ACI/TR/CP + W4A4/W4A8/W3A3 对比 + 逐层 NMSE）
- `results.json` — 实际运行结果
- `run.log` — 运行日志
