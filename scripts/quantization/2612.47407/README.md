# SE / MORSE（arXiv 2612.47407）复现

## 复现内容

1. 在原嵌入维度训练轻量 **Sparsified Expert adapter**（weighted top-k 目标），无需 prefix 或高维投影；
2. **MORSE 混合多专家**恢复跨域/跨语言通用性（稀疏-通用 Pareto 前沿）。

## 运行

```bash
cd scripts/quantization/2612.47407
/usr/bin/python3 demo.py
```

## 与论文的差异

论文在 bge/qwen 三个基座上评测（k=64 保留约 90% 性能，专家头 2.10M 参数）。本复现为合成双语嵌入 + top-k 线性 adapter 训练模拟，验证 SE vs prefix 与 MORSE 混合增益方向。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
域内余弦相似度  SE top-16: 0.6473   prefix 前16维: 0.3473
跨域余弦相似度  单专家: 0.4148   MORSE 混合: 0.5806   (论文: MORSE 提升跨语言通用性)
```
