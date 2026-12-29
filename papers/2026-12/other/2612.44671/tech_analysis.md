# ModuleFit: Preserving Module Composition in Model Merge

- **arXiv ID**: 2612.44671
- **提交日期**: 2026-12-28（v1，abs 页 Submission history，2026-12-28 19:25）
- **主分类**: Artificial Intelligence (cs.AI)
- **分析日期**: 2026-12-30
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要，未读全文；具体数值以摘要声明为准。

## 核心速览

- **研究主题**: 模型合并（model merging）中模块内部组成的保持：层内"一个投影 reset 回基座几乎不影响分数、整组件 reset 大幅掉分"的发现，驱动逐层闭式拟合的合并方法。
- **一句话总结**: ModuleFit 逐层拟合：先闭式拟合每个线性投影，再依次拟合 attention/FFN 组件与整个 decoder block，每专家仅用几百条无标注 prompt；合并六个 Qwen3.5-9B 专家达专家专门化平均的 98.9%，同时保留基座通用能力 96.9%，并开源 MergeBench-VL 基准。

## 方法要点

1. **关键观察**: 专家能力存在于层内模块的组成方式中，而非单权重矩阵。
2. **分层闭式拟合**: 线性投影 → 组件 → 整个 decoder block，层级递进。
3. **数据高效**: 每专家几百条无标注 prompt。

## 关键结果与一句话评价

- 98.9% 专家平均 / 96.9% 通用能力保持；开源 MergeBench-VL（Qwen3.5-9B 与 Gemma-4-12B-IT 两组六专家）。
- **一句话评价**: "合并粒度 = 模块组成粒度"的观察简单有效——免训练合并与多教师蒸馏的差距被显著收窄。
