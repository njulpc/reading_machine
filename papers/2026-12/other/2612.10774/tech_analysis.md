# RegGraft: Region-Aware Block Reuse in Diffusion Transformers

- **arXiv ID**: 2612.10774
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.LG（DiT 块复用 / 区域感知）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 扩散 Transformer 的区域感知块复用：深度维度的功能分区（CKA 揭示）支持跨阶段/跨域块重用。
- **一句话总结**: RegGraft 基于深度相关功能簇观察（Raghu 2019；CKA 矩阵在 200K 与 2M 迭代呈增强的连续区块）：ImageNet 上形状兼容 SiT 复用 FID 增益最大，跨域异构 RDT-1B（机器人动作）与 AudioX 供体增益较小；异构复用（注意力头数/宽度不匹配）用确定性坐标重叠子空间处理；与 REPA/LayerSync 等表示引导范式（训练期持续约束）对比，RegGraft 是结构级复用；CKA 计算：输出重塑 Z^s∈R^{NT_s×d_i}、线性子采样至 ≤512 token 观测，无 token 对齐的成对线性 CKA。

## 研究背景与动机 (Background & Motivation)

- 图像/视频/音频/机器人动作/语言扩散系统普遍用重复 Transformer 块——块复用有结构基础。
- 功能簇：深度相关功能分区随训练增强（CKA 连续区块）。
- 模型增长（函数保持映射、块插入、深度上采样）与模型合并（隐单元对齐、相关特征组合）是前身；RegGraft 取径"区域感知块复用"。

## 核心方法与创新点 (Methodology & Innovations)

1. **CKA 功能簇分析**: 200K/2M 迭代的连续区块结构；无 token 对齐线性 CKA（≤512 观测）。
2. **形状兼容复用**: 同构供体（SiT）直接块重用。
3. **异构复用**: 坐标重叠子空间（确定性），跨头数/宽度。
4. **跨域供体**: 机器人动作（RDT-1B）、音频（AudioX）。

## 实验设计与结果 (Experiments & Results)

- **ImageNet**: 形状兼容 SiT 复用 FID 增益最大。
- **跨域**: RDT-1B/AudioX 供体较小增益（仍正向）。
- **定性**: 图 1 跨域早期目标阶段改进。

## 局限性与未来展望 (Limitations & Future Work)

- 跨域增益小的原因（分布差距 vs 结构不兼容）未拆解。
- CKA 功能簇的因果性（复用收益预测）未建立。
- 供体选择的自动化（哪个块给哪个区域）未系统化。

## 学术启发 (Takeaways for My Research)

1. **"深度=功能区域"是 DiT 的结构先验**: CKA 连续区块证明块角色按深度分化——块剪枝（TinyLoop 10823）与块复用（RegGraft）都应以功能簇而非均匀深度为操作单元。
2. **异构复用的坐标重叠子空间**是低成本的跨架构权重搬运方案，比训练 mapper 便宜。
3. 与 TinyLoop 对照：剪枝删块、RegGraft 换块，二者互补（先分区再决定删/换）。
