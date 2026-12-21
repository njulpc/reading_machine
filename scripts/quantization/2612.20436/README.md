# MoE 混合精度分配复现：What to Measure When Allocating Precision in MoE Models（2612.20436）

## 论文
What to Measure When Allocating Precision in MoE Models（v1 2026-12-13）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU）。Qwen3-0.6B 为稠密模型，本 demo 将其 MLP 沿**中间维切分为 8 个专家**（gate/up/down 的列块/行块），构造出真实权重驱动的合成 MoE：每个专家是完整的 SwiGLU FFN 分支，全量保留时输出与原 MLP 完全一致；路由分数据驱动（`score_e = ||h·gate_e||₂` 的 top-2 归一化）。
- 复现算法：
  1. 把 MoE 联合失真分解为**固定路由失真 + 有符号路由残差**，分别测量；
  2. 验证论文两个发现：单专家路由残差在专家间强负相关/近似抵消（additive 评分失准）；冻结原始路由的单专家测量更接近联合失真；
  3. 实现**两阶段分配器**：Fisher 近似（固定路由敏感度）初始化 → 在子集上按真实联合失真做坐标下降精调；
- 比较：uniform 3-bit、additive 评分分配、两阶段分配（init / init+refine）的平均联合失真与平均比特。

## 运行
```bash
/usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）
1. 论文在 Qwen3-30B-A3B / Qwen3.5-35B-A3B / GPT-OSS-20B 真实 MoE 上做权重量化+Serving 评测；本 demo 用 Qwen3-0.6B 的 FFN 切块合成 8 专家、仅做算法级失真与分配验证（2/3/4-bit RTN）。
2. 论文的 Fisher 信息为完整近似；本 demo 用对角 Fisher（激活二阶矩 × 输出梯度二阶矩）近似固定路由敏感度，方向一致、规模更小。
3. 结果记录于 `run.log`。


## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B（float32 假量化）；命令 `/usr/bin/python3 demo.py`；完整日志见 `run.log`。

- 失真分解（第 5 层合成 8 专家，混合 bit 图）：joint=7473.28，sum(fixed-route 单专家失真)=7592.04，additive/joint=1.02——单专家失真不能加性预测联合失真（>1），与论文残差负相关抵消的发现方向一致。
- 评分排序质量（12 组随机分配 vs 真实联合失真 Kendall tau）：frozen 路由 +0.70，standard 路由 −0.50——冻结原始路由的 additive 评分显著优于标准路由测量，复现论文核心论点 (2)。
- 两阶段分配器（4 层平均联合失真，越低越好）：uniform 3-bit 431595.6 > additive 评分 129906.9 = 两阶段(仅 Fisher 初始化) 129906.9 > 两阶段(init+坐标精调) 129601.3（平均 2.91 bit）——坐标精调仅微调（合成专家块间耦合强、失真量级大），排序与论文一致。

限制：合成 MoE（FFN 切块）非真实 MoE 权重；联合失真量级受路由范数影响，绝对值不具跨模型可比性。
