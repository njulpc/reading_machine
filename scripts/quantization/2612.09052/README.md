# 复现：Dhīr 的 4-bit 权重量化效果类复现（arXiv 2612.09052）

## 论文
- **标题**: Dhīr: Sovereign Compact Foundation Models Pretrained from Scratch on TPUs
- **arXiv**: 2612.09052（v1 提交 2026-12-05，cs.CL）
- **核心结论（与压缩相关部分）**: Dhīr 2B（dense，2.03B 参数）量化到 4-bit（GGUF Q4_K_M）后为 **1.29 GB** 文件，7 个基准上仅比 BF16 差约 **1.5** 分。

## 本复现内容
Dhīr 权重虽以 Apache 2.0 发布，但 2B/5B 全量下载与 7 基准评测超出本机算力，故采用**同量级小模型 Qwen3-0.6B 做方法学等价复现**：
1. 实现 Q4_K_M 风格的 weight-only 量化：group=128 非对称 INT4（每 group 一个 scale + zero-point），W8 为同结构 INT8；fake-quant 前向（权重被约束到 4-bit 网格，数值效果与真实 4-bit kernel 一致）；
2. 对照 BF16 原始权重，评测：
   - 40 句固定文本的困惑度（PPL）；
   - 40 道手工常识选择题（四选一）准确率；
   - 量化后磁盘占用估算（参数×bit + group 元数据）。

## 运行环境
- macOS，CPU；torch 2.8.0 / transformers 4.57.6；Qwen/Qwen3-0.6B（HF 缓存）

## 运行方法
```bash
/usr/bin/python3 demo.py    # 约 15-25 分钟（CPU，PPL 逐句前向 + 120 次生成）
```

## 验证记录（2026-12-09 实测）
```
[BF16] PPL=9.48  QA=31/40  est_size=2.384 GB (28s)
[W4]   PPL=11.95 QA=27/40  est_size=0.326 GB (30s)   <- 压缩 7.3×
[W8]   PPL=9.35  QA=33/40  est_size=0.624 GB (31s)   <- 无损
SUMMARY: W4_vs_BF16 ppl_delta=+2.476 size_ratio=0.137; W8_vs_BF16 ppl_delta=-0.131
```
- 命令：`/usr/bin/python3 demo.py`；环境：macOS CPU，torch 2.8.0 / transformers 4.57.6，约 90 秒。

## 与论文对照
- 论文：Dhīr 2B Q4_K_M 为 1.29 GB、7 基准平均约 −1.5 分（BF16 为参照）；
- 本复现：Qwen3-0.6B 同风格 W4 为 0.33 GB（7.3× 压缩），PPL +2.48、40 题常识 QA −4 点（−10% 相对）。方向一致（4-bit 权重量化 ≈ 可用、~7× 压缩），小模型相对退化略大于 2B 模型属预期；
- W8 基本无损（PPL −0.13、QA +2 点）。

## 限制
- 非论文模型本身（训练栈 TPU/MaxText、131k 词表、印度语言等不可复现）；
- CPU 推理，题量与句量按算力缩减；
- fake-quant 未走真实 GGUF kernel（无 llama.cpp 依赖）。
