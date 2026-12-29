# 复现：2612.44317 PaceKV: Progressive Coding of Shared Activations

- 论文：https://arxiv.org/abs/2612.44317
- 核心主张：自回归视频扩散中共享的 K/V 激活应做**渐进式编码**——越靠前的 token
  分配越多比特（信息论上前导比特承载大部分跨位置增益），同预算下渐进 schedule
  显著优于均匀 schedule，反向（早期低精度）schedule 最差。

## 本复现覆盖范围与简化

- 载体：Qwen3-0.6B `model.layers.2.self_attn` 的真实 K/V cache（4 头，
  T=94 token，D=128），以 per-channel 均匀量化为基元。
- 三条 schedule 在**严格等预算**（平均 bit≈4.00）下比较：均匀 4-bit；
  PaceKV 渐进（位置 i 的 bit 随深度线性下降，bit_i = round(b_max - i·s)，
  对齐到 2–8 整数档）；反向渐进（同一 schedule 镜像到序列后部）。
- 低 bit 档（2/3-bit）用该通道绝对值分位做 clip 的 per-dim 均匀量化，减少 clip 噪声。
- 度量：替换 K、V 后注意力输出的 relMSE（对 BF16 参考），因果 mask 生效。
- 简化声明：单层注意力、数值模拟，未复现论文视频扩散端到端 FVD。

## 实际运行结果（2026-12-30，/usr/bin/python3，torch 2.8.0，CPU）

```
== 载体: qwen3-0.6b layer2 K/V, T=94, D=128
  均匀 4-bit       平均 bit=4.00  注意力输出 relMSE=0.01201
  PaceKV 渐进      平均 bit=3.98  注意力输出 relMSE=0.01050
  反向渐进           平均 bit=3.98  注意力输出 relMSE=0.42406
```

## 与论文对照

- ✅ 方向完全吻合：等预算下渐进 schedule（0.01050）优于均匀（0.01201），
  误差降低约 12.6%；反向 schedule 最差（0.42406，差约 40 倍），验证了
  「前导 token 承载大部分跨位置增益」的核心论断。
- 论文的绝对数字基于视频扩散大模型与 FVD 指标，本小模型单层 relMSE 仅作
  机制级验证。

## 运行

```bash
cd scripts/quantization/2612.44317
/usr/bin/python3 demo.py
```

依赖同 2612.43177（torch + transformers，权重走 HF 缓存，含小张量回退）。
运行约 5 秒（CPU）。
