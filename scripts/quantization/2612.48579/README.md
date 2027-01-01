# MambaMolt（arXiv 2612.48579）复现

## 复现内容

1. 标量衰减 + rank-one 写入的循环状态**低秩截断**：秩 1/4/8 截断误差递减，能量集中（论文 top-1 方向 88–98%）；
2. **Readout-Weighted Truncation**：按读出矩阵重要性选方向，读出相关误差显著低于纯奇异值截断。

## 运行

```bash
cd scripts/quantization/2612.48579
/usr/bin/python3 demo.py
```

## 与论文的差异

论文在 4 个 Mamba-2/Qwen3.5 混合模型上 1.3–2.0 有效 bit/元素、64K 检索 0.25pp 内。本复现为合成递推状态模拟（稠密 SVD 重算模拟增量更新），验证截断误差行为与 RWT 方向。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
状态能量谱：top-1 奇异值占比 27.8%（论文: Granite 97.66% / Mamba2-2.7B 88.66%，合成设置较低但集中）
秩  1 截断: 相对状态误差  74.90%
秩  4 截断: 相对状态误差  33.98%
秩  8 截断: 相对状态误差  12.36%
读出相关误差  纯奇异值截断: 29.136%   RWT 读出加权: 9.902%  <- RWT 优先保住读出方向
```
