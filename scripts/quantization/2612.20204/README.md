# OQER 复现：输出加权低秩量化误差校正（2612.20204）

## 论文
Fixing the Errors That Flip Answers: Output-Weighted Low-Rank Correction for Quantized Vision-Language Models（v1 2026-12-13）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU，float32 假量化，数值与 packed-int kernel 等价）。
- 复现算法：先以校准集前向+反向采集每个线性层的 ① 输入激活二阶矩 `H = E[xxᵀ]` 与 ② 输出梯度二阶矩对角 `g2 = diag E[(∂L/∂y)²]`；对 3-bit RTN 量化残差 `R = W − Q(W)` 做加权低秩重建：
  - OQER：最小化 `‖ G^{1/2} (R − Δ) L ‖_F²`（`H = LLᵀ`），解为 `G^{1/2} R L` 的 top-r SVD 再左右分别乘 `G^{-1/2}`、`L^{-1}`；
  - 对照（论文中的 activation-weighted baseline）：`G = I`，即最小化 `‖ (R − Δ) L ‖_F`。
- 比较：FP32、W3 RTN、W3+激活加权低秩（rank 64）、W3+OQER（rank 64 与 rank 32）。

## 运行
```bash
/usr/bin/python3 demo.py            # 全量线性层
```
环境：`/usr/bin/python3`（torch 2.8.0 + transformers 4.57.6，CPU）；Qwen3-0.6B 权重已在本机 HF 缓存。

## 结果记录
运行输出写入 `run.log`（提交时包含）。本 demo 在校准语料（`_common.CALIB_TEXTS`）上统计权重，在独立评估语料（`_common.EVAL_TEXTS`）上报告 teacher-forcing 困惑度。

## 与论文的差异（诚实声明）
1. 论文面向 VLM（LLaVA-1.5-7B / Qwen2.5-VL-7B）与 POPE/MME 教师分歧指标；本 demo 用 Qwen3-0.6B 语言模型与困惑度代理"答案翻转"（困惑度越低越好，OQER 相对激活加权的增益方向应与论文一致）。
2. 论文用 3-bit 与 MBQ/QIG quantizer；本 demo 用 3-bit RTN 作为基础量化器（OQER 声称可叠加任意 quantizer）。
3. 存储口径：rank-r 校正的额外存储 = `r × (out + in)` 个 FP16 值，日志中报告。


## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B（W3 组 128 假量化）；命令 `/usr/bin/python3 demo.py`；完整日志见 `run.log`。

- 困惑度（wikitext 子集）：FP32 34.49；W3 RTN 1539.61；W3+激活加权低秩 r64 111.03（||D||/||R||=0.34）；W3+OQER r64 **95.49**；W3+OQER r32 129.80。
- 结论：输出加权（OQER）优于激活加权校正，与论文核心主张一致；秩 64→32 精度回落符合低秩截断规律。
- 实现说明：H 用对称平方根 H^{1/2}=QΛ^{1/2}Qᵀ（校准样本 < 维度时 Cholesky 秩亏）；G^{1/2} 用广播乘法避免物化 diag（lm_head 151936² 稠密阵需 92GB，曾致进程被系统杀死，已修复）。

限制：校准仅 8 条文本、秩 64 存储开销未计入 ppl 对比的位宽等价折算。
