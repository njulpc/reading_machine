# WaveFit（arXiv 2612.48034）复现

## 复现内容

1. **波感知 split 选择**：按序列长度分配 attention block 数，预测额外并行何时胜过额外波次开销；
2. 小 thread block 使并发 block 数翻倍（论文 H200 上），长序列获更多 split。

## 运行

```bash
cd scripts/quantization/2612.48034
/usr/bin/python3 demo.py
```

## 与论文的差异

论文为 H200 INT4 decode attention kernel（94 个混合长度批次中位 2.87× FOSCAR）。本复现为解析调度模型模拟，量化数字与论文不可比，验证 split 选择的方向性收益。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
模拟: 132 SM, 大 block=8, WaveFit 小 block=4
批次0: split=1 时间=57549.30  波感知= 7491.30  加速=7.68×  (长序列获更多 split 的比例 0.00)
批次1: split=1 时间=47028.60  波感知= 6549.19  加速=7.18×  (长序列获更多 split 的比例 0.75)
批次2: split=1 时间=62774.70  波感知= 7947.10  加速=7.90×  (长序列获更多 split 的比例 0.44)
论文实数: 中位 2.87×（94 批次），split 选择消融 1.10→2.62×；方向一致。
```
