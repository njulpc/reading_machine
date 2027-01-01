# Tangra/Riptide（arXiv 2612.50965）复现

## 复现内容

1. **Hadamard 旋转的逆折叠进 FFN 输入权重**（load 时一次），运行时零开销——本复现验证折叠与不折叠数值等价；
2. 前向/返回路径**非对称精度**配置的自由度（两方向误差容忍不同）。

## 运行

```bash
cd scripts/quantization/2612.50965
/usr/bin/python3 demo.py
```

## 与论文的差异

论文为 AFD MoE serving 系统（DS-MoE-16B 生产 trace，质量成本降 7.8×）。本复现为小张量激活量化模拟，验证旋转折叠恒等式与双向配置自由度，不涉及延迟测量。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
[旋转折叠] 不折叠 RMS 误差 = 0.03293, 折叠后 = 0.03293
  折叠为 load 时一次性权重变换，运行时零开销（论文: no measurable overhead）
  前向 8-bit: 输入 RMS 误差 0.0092 -> 非线性后输出 RMS 0.0048  (返回 8-bit)
  前向 6-bit: 输入 RMS 误差 0.0374 -> 非线性后输出 RMS 0.0196  (返回 8-bit)
  前向 6-bit: 输入 RMS 误差 0.0374 -> 非线性后输出 RMS 0.0196  (返回 6-bit)
  前向 4-bit: 输入 RMS 误差 0.1657 -> 非线性后输出 RMS 0.0877  (返回 8-bit)
-> 两方向可独立配精度（Riptide 双向 codec 的核心自由度）
```
