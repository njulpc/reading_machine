# MXFP4-BP211（arXiv 2612.50342）复现

## 复现内容

1. **位平面分解** [hi2|mid1|fine1] 的 4-bit **0-ULP 逐位恢复**（编码/解码往返一致）；
2. **渐进精度**：截断平面得 3/2-bit，balanced（3.04 bpw）误差低于 p3-trick 式独立 3-bit（复现 5.4% vs 论文 7.3%）。

## 运行

```bash
cd scripts/quantization/2612.50342
/usr/bin/python3 demo.py
```

## 与论文的差异

论文为 Kimi-K3.1-Pro（2.78T）在双 GB300 上的生产系统（cold 64K prefill +64.9–81.0%）。本复现为位平面编解码数值验证（线性值网格近似 E2M1），不涉及 SWAR/kernel/带宽。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
4-bit 恢复逐位一致（0-ULP）: True
3-bit 平面截断恢复一致率: 0.498   2-bit: 0.253（渐进精度）
相对 L2 误差  balanced(3.04bpw): 0.00211   p3-trick 3bit: 0.00223
balanced 改善 5.4%（论文: 7.3%）
```
