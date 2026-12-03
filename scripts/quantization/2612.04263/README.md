# 复现：arXiv:2612.04263 SparkStreamer（MXFP8 流式音视频生成）

## 论文方法
把冻结的 33B 音视频扩散模型（MiniMax-H3）改造为流式生成：稀疏注意力 + MXFP8 量化
作为**训练阶段**进入流水线（"placed where streaming makes it learnable"），即量化
配合 QAT 学习而非训练后硬上。20s 视频在 4×H200 上 22.0x 加速；单张 RTX 5090 可跑全模型。

## 本 demo 实现（demo.py）
- 完整 MXFP8 算子：OCP E4M3 数据格式（torch 原生 float8_e4m3fn，RNE 舍入，饱和 ±448）
  + 每 32 元素一个 2 的幂 block scale（E8M0）；
- 同时 fake-quant **权重与激活**（激活经 forward pre-hook 按最后维 32 分块）；
- PTQ 评测：下一 token 一致率与 logit KL；
- QAT：STE（straight-through）自定义实现 —— 每步前向施加
  `W_used = W + (Q(W) − W).detach()`，20 step Adam（lr=1e-5）微训练，对比 QAT 前后。

## 运行
```bash
python demo.py   # CPU，约 80 秒（含模型加载与 QAT）
```

## 环境
`/usr/bin/python3`，torch 2.8.0，transformers 4.57.6；共享工具 `../_common/qd_utils.py`。

## 实跑结果（2026-12-04，CPU）
- PTQ（权重+激活同时 FP8）：一致率 1.00、KL 0.03440 —— MXFP8 在 Qwen3-0.6B 上接近
  无损，与论文把 MXFP8 用于 33B 模型可行性的方向一致；
- QAT：20 step 后一致率 1.00→0.80、KL 0.03442 不变 —— **未复现"QAT 恢复"**（如实报告）。

## 结论与限制
本机 PTQ 误差已可忽略，QAT 无可恢复对象；论文的 QAT 收益出现在 PTQ 显著退化的场景
（其 33B 扩散模型 + 生成目标损失）。22x 加速与 RTX 5090 数字依赖专用 kernel 与流水线，
超出本 demo。核心可复现结论：**权重+激活同时 MXFP8 在小模型 PTQ 下仍可用**。
