# FaP（arXiv 2612.49014）复现

## 复现内容

1. **类型条件多基底**：attention sink/分隔符/普通 token 各学 PCA 基底，逐 token 选最小残差基底；
2. **逐系数 0–8 bit 贪心位分配**（Lagrangian 思想）：3 bit 预算下多基底+贪心分配显著优于单一基底固定位宽。

## 运行

```bash
cd scripts/quantization/2612.49014
/usr/bin/python3 demo.py
```

## 与论文的差异

论文在 9 个指令模型上 3 bit 时 LongBench 答案一致率 73–83%（FP8 的 2.7 倍压缩下官方分数无差异）。本复现为合成类型结构 token 的变换编码模拟，验证多基底+位分配机制方向。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
3-bit 预算 KV 重构 MSE:
  单一基底固定位宽 : 0.02467
  FaP(多基底+贪心位分配): 0.00787   改善 68.1%
论文: 3 bit 时 73–83% 答案一致 vs AATC 58–76%（方向一致：类型条件基底+逐系数位分配有效）
```
