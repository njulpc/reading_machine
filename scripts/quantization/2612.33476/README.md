# FisherQuant 复现：轨迹敏感的低比特量化（2612.33476）

## 论文
FisherQuant: Trajectory-Sensitive Low-Bit Quantization for Reasoning Models（v1 2026-12-19）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU，wikitext-2 子集困惑度评测，校准集 32 段）。
- 复现算法核心：按参数对校准轨迹的 Fisher 敏感度（一阶近似：对角 Hessian ≈ 激活二阶矩 × 权重梯度能量）加权分组尺度，使敏感参数获得更小量化步长；对照均匀（per-group absmax）分组量化。
- 评测：W3 / W4 两档，FP32 参照，wikitext-2 PPL。

## 运行
```bash
/usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）
1. 论文在 Qwen3 系列 + R1 蒸馏推理模型上以多任务基准评测；本 demo 仅用 Qwen3-0.6B + wikitext-2 PPL。
2. 轨迹 Fisher 用一阶对角近似，敏感度估计限前 6 层、小校准集，验证趋势而非论文完整数字。
3. 未实现论文的逐层误差补偿（layer-wise error propagation）。

## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B，wikitext-2（约 60 段）；完整日志见 `run.log`。

| 配置 | W3 PPL | W4 PPL |
|---|---|---|
| FP32（参照） | — | 34.49 |
| 均匀分组量化 | 1539.6 | 58.7 |
| 敏感加权分组量化（FisherQuant） | 1473.6 | 57.4 |

- 敏感加权在两档均优于均匀量化（W3：1539.6→1473.6；W4：58.7→57.4），方向与论文一致：Fisher 加权让敏感参数步长更细。
- 但优势幅度有限（W3 相对改善约 4.3%），且 W3 绝对 PPL 远高于 FP32，说明单靠敏感度加权不足以挽救 3-bit——论文同样指出需要误差补偿，与本 demo 观察一致。

限制：单层敏感度截断、一阶 Fisher 近似、小校准集；论文完整数字（多模型多基准）不可直接对比。
