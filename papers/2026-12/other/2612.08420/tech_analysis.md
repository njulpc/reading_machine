# Finding the 1% That Matters for Extreme Video-LLM Compression

- **arXiv ID**: 2612.08420
- **提交日期**: 2026-12-04（v1，abs 页 Submission history；错过 2026-12-04 周五截止，随 2026-12-08 公告组首次出现，此前历史日更分支均未覆盖）
- **主分类**: cs.CV（视频 VLM 极限压缩）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 面向极限视频 LLM 压缩的 1% 关键视觉 token 定位（Q-Evidence 反事实稀疏分析）与弹性预算推理（TokGate/MatryoVid）。
- **一句话总结**: Q-Evidence 用反事实视觉证据发现（3.1）回答"多少 token 足够/这些 token 是否真实证据"（Q1/Q2）；TokGate 以跨编码器 gate 做预算弹性 token 选择（4.4），配合 Matryoshka 元 token（5.2 消融）；附录给出校准（B.1）、逐阶段预填充延迟分解与并发协议（F.1）。

## 研究背景与动机 (Background & Motivation)

- 免训练视频 token 压缩（2 节相关工作）在预算内保精度，但"极限预算（1% 级）下哪些 token 真正承载证据"缺乏系统刻画。
- 反事实视角：若删除某 token 集导致答案翻转，则该集是关键证据——这给出超越注意力/相似度的因果性标准。
- 弹性预算：不同查询需要不同预算，固定预算不是最优。

## 核心方法与创新点 (Methodology & Innovations)

1. **Q-Evidence（3 节）**: 反事实视觉证据发现与验证——gate 参数化等价于物理 token 删除（A.1）。
2. **TokGate（B.2）**: 跨编码器 token 选择门，输入表示与交叉编码细节见附录。
3. **Matryoshka 元 token（5.2）**: 嵌套预算的元 token 表示。
4. **预算弹性推理（4.4）**: 逐查询预算消融（E.3）与跨骨干迁移（B.3）。

## 实验设计与结果 (Experiments & Results)

- **Q1/Q2 回答**: 稀疏视觉证据的充分性（A.2 稀疏度、gate 分布、类别分解）。
- **主结果**: 极限 token 预算下的性能（5.1）；额外保留预算 γ∈{15%,25%} 的消融。
- **系统分析**: F.1 逐阶段预填充延迟分解与并发协议。

## 局限性与未来展望 (Limitations & Future Work)

- 反事实发现的计算成本（每查询优化）与在线部署的折衷未充分报告。
- 1% 级预算是极限展示，常规预算（10-25%）下相对 YOYO/MassVID 的优势需统一口径比较。
- 跨骨干迁移（B.3）的精度保持率未在档案中给出具体数字。

## 学术启发 (Takeaways for My Research)

1. **反事实证据标准是 token 压缩的因果性升级**: 注意力/相似度是相关性证据，反事实翻转才是因果证据——对 KV 稀疏化评估同样有方法论意义。
2. **预算弹性（per-query budget）**代表压缩从"固定预算"到"按需预算"的范式转移。
3. Matryoshka 元 token 与弹性预算的组合，与 LLM 混合精度（per-layer/per-tensor 自适应）在结构思想上同构。
