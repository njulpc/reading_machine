# EntroMCU（arXiv 2612.50328）复现

## 复现内容

1. **三值 GEMM**：权重 {-1,0,+1}，乘加退化为加减；
2. **熵编码权重传输**：霍夫曼编码实际 bit/权重 1.0–1.7 bit（对 INT8 压缩 79–87%），权衡零值比例与精度。

## 运行

```bash
cd scripts/quantization/2612.50328
/usr/bin/python3 demo.py
```

## 与论文的差异

论文面向 Cortex-M55 MCU 部署 Gemma 3 270M（含 KV 感知内存管理与 ExecuTorch 图变换）。本复现仅覆盖前两个算法思想的小张量模拟，不涉及 MCU 工具链。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
阈值 0.02: 零权重比例 0.31  输出相对误差 0.5142  熵编码 1.65 bit/权重 (INT8 = 8.0, 压缩 79%)
阈值 0.05: 零权重比例 0.68  输出相对误差 0.6537  熵编码 1.32 bit/权重 (INT8 = 8.0, 压缩 84%)
阈值 0.10: 零权重比例 0.95  输出相对误差 0.9247  熵编码 1.05 bit/权重 (INT8 = 8.0, 压缩 87%)
```
