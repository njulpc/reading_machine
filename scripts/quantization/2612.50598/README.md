# FoldQuant VLA（arXiv 2612.50598）复现

## 复现内容

1. **outlier 折叠 W4A4**：主权重清零 outlier 列由 fp16 小分支承担，分解恒等 W x = W_main x + W_out x 精确成立；
2. 折叠后 W4A4 误差较直接 W4A4 降约 95%（合成小张量）。

## 运行

```bash
cd scripts/quantization/2612.50598
/usr/bin/python3 demo.py
```

## 与论文的差异

论文在 Intel Arc Pro B70 上服务 π0.5（52.8 ms BF16 → 24.0 ms hybrid，LIBERO 98.1%）。本复现为小张量线性层量化模拟，验证折叠恒等式与误差收益，不涉及 VLA 模型与硬件。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
直接 W4A4 相对误差: 0.28479
FoldQuant W4A4+fp16 outlier: 0.01528
误差降低 95%
精确性验证 ||W x - (W_main x + W_out x)|| = 0.0 （分解恒等）
论文实数：B70 上 BF16 52.8ms -> hybrid 24.0ms，LIBERO 98.1%（非劣于 96.85% 公布值）
```
