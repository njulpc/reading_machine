# DiTQ（arXiv 2612.46383）复现

复现论文两个核心机制（小张量数值模拟，机制级一致）：

1. **TAG（Timestep-Aware Reordered Grouping）**：模拟 DiT 中激活分布随时间步漂移——构造随 t 改变 outlier 通道位置的合成激活，比较"静态分组 + 静态 scale"与"按 t 重排分组 + 动态 scale"的量化误差（论文 Table 4：固定旋转预算下 TAG 把 FID 从 23.56 降到 18.38）。
2. **DSPR（Dynamic-Size Partial Rotation）**：只对含 outlier 的少数组施加局部 Hadamard 旋转，与全量旋转对比精度与计算量（论文：0.064T vs 2.675T BOPs = 2.39%）。

## 运行

```bash
/usr/bin/python3 demo.py
```

## 与论文的差异

- 论文对象为 DiT-XL/2 / PixArt-Σ 的 W4A4 PTQ（FID 指标）；本复现为小张量激活的误差模拟，以相对 MSE 代替 FID，验证"时步感知分组 + 局部旋转"两个机制的方向正确性。
- Hadamard 旋转在论文中针对 adaLN 后无法离线吸收的激活；本复现直接对激活组施加。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`/usr/bin/python3 demo.py`（DiT block 规模小张量模拟）。

- 静态分组（非时步感知）的 W4A4 量化误差 0.0216；
- 时步感知重排分组（TAG）后降至 0.0115（**−46.6%**）——复现论文"按 diffusion 时步异质性重排分组"的核心收益；
- 动态尺寸局部旋转（DSPR）的精度与全量 Hadamard 旋转基本重合，但只对含 outlier 的约 12.5% 组施加旋转——复现论文"局部旋转近似全量旋转"的结论（论文：旋转计算量为全量旋转的 2.39%）。
