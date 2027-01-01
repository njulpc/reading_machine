# EchoQuant（arXiv 2612.48228）复现

## 复现内容

1. 4-bit 权重拆 hi3 + lo1，**后续循环复用上一循环的 LSB 修正** c_{t-1}，误差恰为 c_t − c_{t-1}（恒等式数值验证）；
2. 锚点循环读全 4 bit、其余循环只读 hi3，读取量节省（论文平均 13.7%，精度仅降 0.33pp）。

## 运行

```bash
cd scripts/quantization/2612.48228
/usr/bin/python3 demo.py
```

## 与论文的差异

论文在四个循环模型 + 三种量化方法上评测（GPU 实现 2.80× Humming）。本复现为小张量循环模拟，验证恒等式与读取-精度权衡，不涉及 kernel 实现。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
循环 4 次, 锚点=第 1 循环:
  复用误差 vs 无修正误差（最后一循环）: 1.43243 vs 32.43419
  每权重每循环平均读取: 3.25 bit -> 节省 18.8%  (论文: 每 token 两锚点循环读 4 bit, 平均省 13.7%)
  论文恒等式 ||y_t - y_hat|| = ||c_t - c_{t-1}||: 0.30802 ≈ 0.30802
```
