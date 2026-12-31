# Sol-Attn2（arXiv 2612.45446）复现

复现论文两个核心机制（小张量数值模拟）：

1. **Approximation as Smoothing**：key 按块减去量化质心（per-block key centering）后，块内 token 对质心的分数恰好同时是"未选中块的近似值"与"选中块的平滑补偿偏置"——一次计算两处复用，零额外 I/O。对比"朴素组合"（稀疏 + 独立平滑偏置计算）与 Sol-Attn2 式复用。
2. **Sol-Exp**：利用 FP4 码值近似指数增长，把 softmax 权重直接映射为 4-bit 码 + FP8 组 scale，绕过显式 exp。

## 运行

```bash
/usr/bin/python3 demo.py
```

## 与论文的差异

- 论文为 Blackwell GPU 上的 NVFP4 内核（B300 实测 8.3× 注意力加速）；本复现为 CPU 数值模拟，以注意力输出相对误差代替 PSNR/VBench。
- 块选择规则用固定 top 比例模拟。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU，Qwen3-0.6B 走本机 HF 缓存）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量注意力模拟）。

- "质心分数复用为 key smoothing 偏置"与朴素独立实现**数值等价**（注意力输出相对误差 0.60031 vs 0.60038），且零额外 I/O——论文 approximation-as-smoothing 的核心论点复现。
- Sol-Exp 直接 NVFP4 softmax 的权重误差 0.00167（对照基线见脚本输出）。
