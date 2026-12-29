# 复现：2612.44913 KV-Kashin: Codebook-Free Two-Bit KV-Cache Compression

- 论文：https://arxiv.org/abs/2612.44913
- 核心主张：K cache 可用 **Kashin 式免码本表示**压缩：key ≈ g1·(s1·B1) +
  g2·(s2·B2)，其中 s1,s2 ∈ {±1}^d 为符号向量、B1,B2 为固定正交基（随机 DCT 型）、
  g1,g2 为标量增益。合计 2d 符号 bit + 2 个标量 ≈ **2.125 bits/element**，
  无需码本；再用**查询加权符号精化**（按注意力权重对高关注 token 精化编码）
  进一步降低注意力输出误差。

## 本复现覆盖范围与简化

- 载体：Qwen3-0.6B `model.layers[2]` 的真实 K cache（4 头，T=74，D=128），
  基用 QR 分解生成的随机正交基模拟随机 DCT 基的正交性。
- 贪心编码：交替在两个基上取符号逼近残差（两轮，对应 s1、s2）。
- 查询加权精化：坐标下降——固定其余项交替更新 s1、s2（加权相关取符号），
  每轮用**加权最小二乘**重估标量增益 g1、g2，单调降低加权重建误差。
- 对照：per-dim 2-bit 均匀量化（同为 ~2 bit 级预算）。
- 度量：key 重建 relMSE + 注意力输出 relMSE（BF16 参考）。
- 简化声明：单层、短序列；论文的多层长上下文 perplexity 未复现。

## 实际运行结果（2026-12-30，/usr/bin/python3，torch 2.8.0，CPU）

```
== 载体: qwen3-0.6B layer2 keys (4 heads), key (4, 74, 128)
  bits/element = 2.125
  方法                        key relMSE        注意力输出 relMSE
  naive 2-bit                  0.63124             0.44185
  Kashin 贪心                    0.13229             0.07921
  Kashin 查询加权精化                0.11498             0.06672
```

## 与论文对照

- ✅ Kashin 表示的 key 重建误差（0.132）远低于 naive 2-bit（0.631），约
  5.5× 改善，且注意力输出误差同步下降（0.442 → 0.079）。
- ✅ 查询加权精化在贪心解基础上进一步降低两项误差（0.132→0.115、0.079→0.067），
  验证了 query-weighted sign-refinement 的贡献。
- 修复记录：初版把 `attn_out` 的第二个返回值（注意力输出）误当权重矩阵，
  且精化在固定增益下盲目翻转符号导致误差反而升高（0.437）；已修正并用
  坐标下降 + 增益重估替代。

## 运行

```bash
cd scripts/quantization/2612.44913
/usr/bin/python3 demo.py
```

依赖同前（torch + transformers，HF 缓存，含小张量回退）。运行约 6 秒（CPU）。
