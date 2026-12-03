# 复现：arXiv:2612.02787 Frozen VLMs for Low-SWaP Spacecraft Inspection

## 论文方法
冻结 SAM3 做航天器部件分割（文本 prompt 指定目标）。关键部署结论：weight-only INT8
量化使权重几乎减半（16-bit 基线），但 edge 板（Jetson Orin Nano）上**反而变慢**（无
INT8 kernel）；剪枝 30% encoder MLP 通道使 edge 板约快 10% 且无精度损失（其编码器
经过 label-free 适配）。

## 本 demo 实现（demo.py）
以 Qwen3-0.6B 为对象复现两个部署结论：
1. per-channel INT8 weight-only 量化：字节对比（FP32 / 论文等价 FP16 基线）、下一
   token 一致率与 logit KL；CPU 真实计时：FP32 前向 vs 烘焙 INT8 值前向 vs 逐次
   "量化+反量化"前向（模拟无 kernel 的 weight-only 推理路径）；
2. 结构化剪枝 MLP 中间通道（10%/20%/30% 扫描；重要性 = up/gate 行范数 + down 列范数），
   剪后 down_proj 同步删列。

## 运行
```bash
python demo.py   # CPU，约 30 秒（含模型加载）
```

## 环境
`/usr/bin/python3`，torch 2.8.0，transformers 4.57.6；共享工具 `../_common/qd_utils.py`。

## 实跑结果（2026-12-04，CPU）
- INT8：FP32 2384.2MB → 597.1MB（3.99x；相对 16-bit 基线 2.00x，与论文"nearly
  halves"一致）；一致率 0.80，KL 0.05986；逐次量化+反量化前向 486ms vs FP32 86ms
  （慢 5.6x）—— **复现"INT8 无 kernel 反而变慢"**；
- 剪枝扫描：10% → KL 4.32；20% → 7.78；30% → 一致率 0.00、KL 9.89（速度仅 1.15x）。

## 结论与限制
(1) INT8 内存收益与"无 kernel 变慢"均复现；(2) **一次性幅值剪枝未复现"30% 无损"** ——
论文该结论依赖其 label-free 适配流程（剪枝在适配后测量），未适配 LLM 一次性剪 30%
通道严重退化，如实报告。论文 AP 0.390、Jetson 1.99s/帧等数字依赖 SAM3 与航天数据，
超出本 demo（见 tech_analysis.md）。
