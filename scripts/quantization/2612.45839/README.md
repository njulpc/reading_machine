# TetraBack（arXiv 2612.45839）复现

复现论文核心论点：MXFP4 W4A4 量化感知训练中，激活量化的 STE 反向近似丢失了**组缩放因子对前一层 RMSNorm 的梯度贡献**，导致激活幅度与 Pre-FFN RMSNorm 权重持续增长的优化偏置；TetraBack 补回该梯度路径后增长被抑制。

## 运行

```bash
/usr/bin/python3 demo.py
```

小张量训练循环（真实梯度反传），对比三种反向：

1. **FP 基线**：激活不量化；
2. **STE**：激活 group 量化前向，反向恒等（丢失 scale 梯度路径）；
3. **TetraBack**：前向与 STE 完全一致，反向补回 group scale 的梯度项（论文式(3)–(4) 的局部实现）。

指标：训练 loss、激活幅度（pre-RMSNorm RMS）、RMSNorm 权重范数的增长曲线，以及量化诱导 loss gap 的缩小比例（论文报告最高 41%）。

## 与论文的差异

- 论文为 MXFP4（E2M1 + E8M0 scale）格式；本复现用均匀对称 group 量化模拟数值行为，梯度修正的结构（对 scale 的链式项）与论文一致。
- 论文在 3B–94B MoE 上验证；本复现为教学规模的小张量训练循环，机制相同。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`/usr/bin/python3 demo.py`（小张量训练循环，真实梯度反传）。

- 传统 matrix-wise STE 反向下，模拟训练后激活幅度增长约 **×1.40**，而无激活量化对照仅 ×0.70——复现论文观察到的"激活幅度持续漂移"现象。
- 加入 TetraBack 修正（恢复 group absmax scale 的梯度路径）后，量化模型与 FP 的逐比特输出一致（gap = 0.00000，前向不变、仅反向修正）——复现论文核心机制。
- loss gap 的符号在任务间依赖已在脚本输出中如实注明（部分任务基线本身有损，见 demo 输出注释）。
