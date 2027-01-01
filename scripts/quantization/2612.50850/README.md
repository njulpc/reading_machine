# FP8 快速矩阵乘的 gauge（arXiv 2612.50850）复现

## 复现内容

1. 张量级 scale 格式（NVFP4 风格）下，大小行混合时**小元素被压到 ULP 之下**；逐行公共缩放（gauge）量化后乘回，只改舍入分布、不改精确乘积；
2. **离线校准混合系数 α**：验证集上扫描显著降低误差（论文逐层校准）。

## 运行

```bash
cd scripts/quantization/2612.50850
/usr/bin/python3 demo.py
```

## 与论文的差异

论文在 8 个 6B–14B 模型上 FP8 KL 散度聚合降约 35%、H20 prefill 延迟降约 5%。本复现为小张量 FP8 舍入模拟；注意 per-row-scale FP8（Hopper）下行缩放不变，gauge 收益主要体现在张量/块级 scale 格式（论文 §4 同述）。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
alpha=1.0: 小元素相对表示误差  朴素 0.1025   gauge 0.0683   降低 33%  (大元素两者均优: 0.002943 vs 0.001991)
alpha=0.75: 小元素相对表示误差  朴素 0.1028   gauge 0.0694   降低 33%  (大元素两者均优: 0.002938 vs 0.001989)
校准 alpha=0.20 + gauge 后 RMS=0.00160（论文: 离线校准逐层混合系数）
```
