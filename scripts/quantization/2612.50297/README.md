# Mamba 位分配（arXiv 2612.50297）复现

## 复现内容

1. 经验 Fisher 的分组粒度（row vs diagonal）**随坐标系改变优劣**（论文：Mamba-1 row 优、Mamba-2 相反、旋转后 row 复优）；
2. **恢复 gate/value 行精度**可回收大部分损失（论文 0.285/0.299 nats）。

## 运行

```bash
cd scripts/quantization/2612.50297
/usr/bin/python3 demo.py
```

## 与论文的差异

论文在 Mamba-1/2 真实权重上系统扫描。本复现为合成线性层 + Hessian 代理模拟，验证分组粒度与坐标系的关系方向。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
原始坐标  diag 分组: 量化 RMS 误差 0.05665
原始坐标   row 分组: 量化 RMS 误差 0.05702
旋转后  diag 分组: 量化 RMS 误差 0.00508
旋转后   row 分组: 量化 RMS 误差 0.00491

-> 分组粒度相对优劣随坐标系变化（论文: Mamba-1 row 优, Mamba-2 相反, 旋转后 row 复优）
恢复 1/4 gate/value 行到 4-bit 后误差: 0.08357 vs 全 2-bit: 0.09550
```
