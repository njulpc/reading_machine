# Where to spend scene tokens in 3D large multimodal models (Fovea3D)

> arXiv: 2612.03825 ｜ v1: 2026-12-02 ｜ 主分类: cs.CV ｜ 证据边界: 基于摘要与 abs 页，未精读全文。

## 核心速览

- **研究主题**：3D 大模型的 scene token 预算分配——几何/物体性 tokenizer 与指令无关地分配 token，但不同指令需要不同区域的细节。
- **一句话总结**：Fovea3D 受中央凹视觉（foveal vision）启发，做指令条件的 scene tokenizer：轻量 steering stream 从指令+冻结多尺度 3D 特征估计区域相关性，相关性引导沿 Hilbert 曲线合并整个 superpoint、在固定预算内自适应 token 空间范围（指令相关区保细节、周边留粗上下文）；物体标注监督相关性预测与 LM 对相关 token 的注意力；六个基准上 referring segmentation、dense captioning、QA 全面更优，预算越紧优势越大。

## 研究背景与动机 (Background & Motivation)

3D 大模型把稠密点云压成有限数量 scene token。已有 tokenizer（几何/物体性驱动）**与指令无关**地分配 token——但"找红色椅子的把手"和"描述整个房间"需要的空间分辨率完全不同。Fovea3D 的类比是人眼中央凹：中央高分辨率、周边粗视野。关键设计约束：预算固定、合并单元是 whole superpoint（沿 Hilbert 曲线组织空间局部性）、tokenizer 要轻（不能为分配 token 花太多算力）。

## 核心方法与创新点 (Methodology & Innovations)

1. **指令条件 tokenizer**：相关性由指令决定——同一 scene、不同指令 → 不同 token 划分。
2. **轻量 steering stream**：从指令和**冻结**的多尺度 3D 特征估计区域相关性——不训练大特征提取器，控制开销。
3. **Hilbert 曲线上的 superpoint 合并**：相关性引导沿 Hilbert 曲线合并整个 superpoint——空间局部性天然保持（相邻 superpoint 在曲线上相邻），token 的空间范围随相关性伸缩。
4. **双重监督信号**：物体标注同时监督（a）相关性预测（b）LM 对相关 token 的注意力——注意力监督的目标由"每个 token 内 superpoint 分组"计算。
5. **预算自适应**：固定预算内保留更多指令相关信息；预算越紧优势越大（摘要明确：gains widening as the budget shrinks）。

## 实验设计与结果 (Experiments & Results)

- **设置**：六个 3D 基准（referring segmentation、dense captioning、QA）。
- **关键数字**：六基准全面优于基线（摘要未给逐基准数字表）；消融验证各设计有效；收益随预算缩小而扩大。

## 局限性与未来展望 (Limitations & Future Work)

- steering stream 的相关性估计依赖指令理解质量——模糊/多义指令下的分配行为未分析。
- Hilbert 曲线维度：3D 点云映射到 1D 曲线的局部性损失（曲线邻域≠空间邻域的边界效应）未量化。
- 只验证冻结 tokenizer + 固定 LM 的设置；端到端联合训练的潜力未释放（可能更好，但会引入训练成本）。

## 学术启发 (Takeaways for My Research)

1. **"指令条件 token 预算分配"**是条件计算（conditional computation）在 3D token 化的实例——对 LLM 的对应物：提示条件的长文本 KV 预算分配（根据问题决定哪些上下文区域需要高精度 KV）。
2. **Hilbert 曲线保持空间局部性**是点云/视频 token 组织的通用技巧——与 SemCurve（2612.05158，语义曲线）互补：一个是空间填充曲线保几何局部性、一个是语义曲线保内容连贯性。
3. "预算越紧优势越大"是条件化方法的理想属性——评估压缩/token 分配方法时应专门报告低预算区间的表现。
