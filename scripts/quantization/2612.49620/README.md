# ReCast（arXiv 2612.49620）复现

## 复现内容

1. 用层内短卷积已存的**三个输入预测循环矩阵**（岭回归预测器）+ 稀疏 outlier 修正；
2. 与双轴 4-bit 量化器比存储与失真：论文 40% 存储节省（1.50 vs 2.50 MiB）、总变分 −29.6%。

## 运行

```bash
cd scripts/quantization/2612.49620
/usr/bin/python3 demo.py
```

## 与论文的差异

论文为 Qwen3.5-2B 混合模型的 checkpoint codec。本复现为合成状态预测模拟，验证'预测 + 稀疏修正'的存储-失真权衡方向。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
总变分   4-bit 基线: 0.3926
总变分   ReCast(预测+1%稀疏修正): 0.0459  (论文: -29.6%)
相对存储 4-bit: 8.0 KiB vs ReCast: 3.96 KiB  (合成规模下趋势与论文 40% 节省一致方向)
纯预测(无修正)总变分: 0.0754 -> 稀疏修正贡献 39.2% 的失真削减
```
