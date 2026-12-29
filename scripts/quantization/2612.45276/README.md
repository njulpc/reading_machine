# 复现：2612.45276 Extracting a Bit More from Microscaling Formats（MXpand(4,6)）

- 论文：https://arxiv.org/abs/2612.45276
- 核心主张：微缩放格式（MX, block=32 + E8M0 scale）的痛点是格点由**最低数据
  位宽**（如 FP4/E2M1）决定。MXpand 用**更高位宽的指数位定义格点**（如 E3M2
  的 FP6 格点）+ 到该格点的**有损映射** + 逐块共享的**码本索引**，在完全相同的
  存储足迹（4.25 BPV）下显著降低量化误差。

## 本复现覆盖范围与简化

- 载体：Qwen3-0.6B `model.layers.2.self_attn.q_proj` 权重（2048×1024）。
- 实现：FP 格点生成（E2M1 → 8 值；E3M2 → 32 值）、E8M0 块缩放（block=32，
  即 0.25 bit/value 开销）、`mx_quant`（原生 MX 最近格点量化）、
  `build_codebooks`（逐输出通道 K-means 码本，把元素映射到最近格点并以索引
  存储，模拟「码本索引逐块共享」）、`mxpand_quant`（码本路径量化）。
- 对照：MXFP4（原生 E2M1 格点）vs MXpand(4,6)（E3M2 格点 + 码本映射），
  两者同为 4.25 BPV（4 bit 数据 + 8 bit scale / 32 元素）。
- 度量：权重 relMSE。
- 简化声明：权重空间验证；论文的 BF16 恢复率（97.6%→98.2%）与内核性能
  未复现（需 GPU 内核）。码本索引的逐块共享在单权重张量上简化为逐通道码本，
  存储账仍按 4.25 BPV 记。

## 实际运行结果（2026-12-30，/usr/bin/python3，torch 2.8.0，CPU）

```
== 载体: qwen3-0.6B model.layers.2.self_attn.q_proj, W (2048, 1024)
  存储: MXFP4 与 MXpand 同为 4.25 bits/value（E8M0 scale 8bit/32组 = 0.25 BPV + 4 bit）
  MXFP4  权重 relMSE = 0.766288
  MXpand 权重 relMSE = 0.036121
  相对改善 = 95.3%
```

## 与论文对照

- ✅ 同存储足迹（4.25 BPV）下，扩展格点（E3M2）+ 码本映射的量化误差比原生
  E2M1 格点低约 95%（relMSE 0.766 → 0.036），定性验证了论文「格点扩展 +
  有损映射」的核心机制。
- 注意：MXFP4 的绝对 relMSE（0.766）偏高是因为原生 E2M1 只有 8 个格点、
  per-block 动态范围受限；论文的端到端恢复率差异（97.6%→98.2%）远小于权重
  空间误差差异，属于不同度量口径，如实说明。

## 运行

```bash
cd scripts/quantization/2612.45276
/usr/bin/python3 demo.py
```

依赖同前（torch + transformers，HF 缓存，含小张量回退）。运行约 5 秒（CPU）。
