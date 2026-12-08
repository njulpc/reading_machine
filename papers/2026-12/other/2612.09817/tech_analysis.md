# CMoE: Coarse-Grained Structured Sparsity in LLMs for Efficient Compute and Data Movement

- **arXiv ID**: 2612.09817
- **提交日期**: 2026-12-06（v1，abs 页 Submission history）
- **主分类**: cs.LG（粗粒度结构化稀疏 / MoE 化）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 把 LLM 注意力头与 FFN 转换为粗粒度结构化稀疏（CMoE）：按 MoE 方式条件激活参数子集，同时省计算与数据搬运。
- **一句话总结**: 在 1B LLaMA 2 与 Falcon（C4 250M token 子集训练）上扫描专家数 E∈{4..64}：50% 稀疏 + 推理时 logit biasing 时 LLaMA 2 上计算 2×↓、数据搬运约 4×↓、困惑度基本持平；75% 稀疏时 4×/4.5×、困惑度惩罚更高；收益在 250M-13B 规模保持；GPU 服务器概念验证显示端到端加速。

## 研究背景与动机 (Background & Motivation)

- LLM 规模指数增长，数据搬运（每输入 token 反复加载/卸载权重）是推理主导成本（Pope et al., 2023）。
- 匹配数据流架构的平台（AMD Versal AI Engine、华为 UB-Mesh、Tenstorrent）要求粗粒度结构化稀疏。
- MoE 条件激活参数子集扩展参数不扩展计算（Shazeer 2017 起）；注意力头可选择性抑制/移除（Michel 2019、Voita 2019）。
- 与训练式 MoE（router+experts 端到端联合训练，质量高但训练贵）不同，CMoE 是后训练稀疏化（对比 Frantar & Alistarh 2023、Sun et al. 2024）。

## 核心方法与创新点 (Methodology & Innovations)

1. **粗粒度结构化稀疏**: 头/FFN 级块稀疏（面向数据流硬件），非细粒度。
2. **MoE 化形式**: 稀疏模块表达为 MoE（router+experts），激活子集。
3. **推理时 logit biasing**: 推理阶段的偏置校正，50% 稀疏下困惑度持平的关键。
4. **规模扫描**: E∈{4..64}，250M-13B。

## 实验设计与结果 (Experiments & Results)

- **50% 稀疏**: LLaMA 2 计算 2×↓、数据搬运 ~4×↓、困惑度基本持平。
- **75% 稀疏**: 4×/4.5×，困惑度惩罚更高。
- **规模**: 250M-13B 趋势保持；GPU 概念验证端到端加速。

## 局限性与未来展望 (Limitations & Future Work)

- 75% 稀疏的困惑度惩罚随规模变化曲线未细化。
- logit biasing 的机制（纠偏还是补偿）缺深入分析。
- 数据流平台上的实测（非 GPU 概念验证）未做。

## 学术启发 (Takeaways for My Research)

1. **"稀疏=MoE"视角**: 后训练稀疏化可表达为 MoE 化，复用 MoE 的基础设施（router、负载均衡）——对 LLM 剪枝（Wanda 类）是框架级简化。
2. **数据搬运 4× > 计算 2×**: 收益不对称说明权重搬运是主瓶颈，结构化稀疏的硬件价值大于算术价值。
3. 面向 Versal/UB-Mesh 等新硬件的稀疏格式设计是值得跟进的交叉方向。
