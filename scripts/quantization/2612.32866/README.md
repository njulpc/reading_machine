# ZipSRAdamW 复现：无 FP32 主副本的 4-bit AdamW 纯 torch 仿真（2612.32866）

## 论文
ZipSRAdamW: Masterless 4-Bit AdamW via Emb32/LN32 Protection, Zero-Division Preconditioner-Space Stochastic Rounding, and Single-Pass Fused Triton Kernels（v1 2026-12-20）

## 复现内容
- 目标：小 MLP 回归（拟合 y=sin(x)+噪声），对照 FP32 AdamW 与 ZipSR 版。
- 复现算法（CPU 小规模数值验证）：
  1. **Emb32/LN32 保护**：1D 参数（bias）保持 FP32；2D 权重用无偏 BF16 随机舍入（SR）作主权重，无 FP32 主副本；
  2. **4-bit 二阶矩**：v 在 log2 域做 4-bit 分组量化（Dyn4/NF4 思想，保相对分辨率，避免线性量化把小的 v 压成 0 导致 denom 坍塌——代数零除问题的软件规避）；
  3. **预条件空间更新**：v_hat 偏置校正后 denom=sqrt(v_hat)+eps，更新方向与 AdamW 一致；
  4. 指标：SR 无偏性 E[SR(x)−x]、最终 loss 与 FP32 的差距、存储核算 B/p。
- 结论验证目标：ZipSR 收敛与 FP32 AdamW 一致；存储落在论文 3.10–3.70 B/p 区间。

## 运行
```bash
/usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）
1. 论文为 Triton 融合 kernel（CUDA SM75/80/120 + ROCm），本机无 GPU Triton，速度对比（1.65×–14.3×）不可复现，仅复现数值行为与存储核算。
2. 论文 v4-bit 用预条件空间 SR 与 L1 码本，本 demo 用 log2 域分组量化近似其"保小值分辨率"效果；Philox-7 RNG 未复现（SR 无偏性已单独验证）。
3. 网络为小 MLP（124M 级都不到），Qwen2.5-1.5B RLVR 检查不可复现。
4. 结果记录于 `results.json`。

## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU；命令 `/usr/bin/python3 demo.py`，完整日志见 `run.log`。

- **SR 无偏性**：E[SR(x)−x] = −1.16e-14 ≈ 0，随机舍入无偏成立。
- **收敛一致性**：FP32 AdamW 最终 loss 0.009220；ZipSRAdamW 0.009041（差距 1.79e-4），收敛一致——4-bit 二阶矩 + BF16 主权重的数值路径稳定。
- **存储核算**：BF16 主权重 2.0 + BF16 m 1.0 + 4-bit v 0.5 + FP32 杂项 0.1 = **3.60 B/p**，落在论文 3.10–3.70 B/p 区间。
- 调试记录：线性域量化 v 时 76.6% 元素被压为 0 导致 denom=eps 爆炸（复现了论文"零除"问题的危害）；改 log2 域量化后收敛正常。

限制：小网络、300 步、无 kernel 速度；论文的消融（Cautious-2D −0.0732/−0.1259 nat）与 RLVR 检查未复现。
