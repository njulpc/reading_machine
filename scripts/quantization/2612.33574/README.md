# MxGemmini 复现：融合多格式微缩放的软硬件协同（2612.33574）

## 论文
MxGemmini: Hardware-Software Co-design of Fused Multi-Format Microscaling for Mixed-Precision LLMs（v1 2026-12-19）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU，wikitext-2 PPL）。
- 复现算法核心：MX 微缩放（块大小 32）下的混精度策略——敏感层（attention / MLP）给高精度格式 E4M3，其余层给低精度 E3M2（MXFP6 档），对照均匀 MXFP8 / MXFP6；用 PPL 与"能效代理 = Σ 位宽 × 参数量"评估。
- 评测：4 种配置的 wikitext-2 PPL 与能效代理。

## 运行
```bash
/usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）
1. 论文为硬件-软件协同设计（融合单元面积/周期/能效实测）；本 demo 仅复现其精度-能效权衡的软件侧，能效用位宽线性代理，硬件数字不可复现。
2. 混精度粒度为模块级（全部 attention 层 vs 全部 MLP 层），非论文的逐层敏感度搜索。

## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B，wikitext-2；完整日志见 `run.log`。FP32 参照 PPL = 34.49。

| 配置 | wikitext-2 PPL | 平均位宽（代理） |
|---|---|---|
| 均匀 MXFP8 | 37.2 | 8 |
| 混精：attention=E4M3，其余 E3M2 | 258.9 | ~6 |
| 混精：MLP=E4M3，其余 E3M2 | 511.1 | ~6 |
| 均匀 MXFP6（E3M2） | 333.5 | 6 |

- 关键发现：attention 远比 MLP 敏感——给 attention 高精度（E4M3）+ 其余 E3M2 得 258.9，而反过来给 MLP 高精度得 511.1，两者都差于均匀 MXFP8（37.2）。这说明在 Qwen3-0.6B 上 MXFP6（E3M2）本身就是精度悬崖，任何模块降到 E3M2 都代价巨大。
- 论文的"混精等能量优于均匀"趋势在本 demo 未被证实：位宽从 8 降到 6 的损失（37→258+）远超混精收益。该结论可能因模型小（0.6B）、对量化更敏感。
- 补充：E2M1（MXFP4）全模型 PPL 达 5e13 量级，完全不可用，未列入上表（见 `run.log`）。

限制：软件侧代理、模块级粒度；论文的硬件能效（pJ/op）与端到端加速数字不可复现。
