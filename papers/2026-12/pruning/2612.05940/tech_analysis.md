# MosaicAttention: Dual-Pooled Sparse Attention for Accelerating Multi-View 3D Geometry Transformers

> arXiv: 2612.05940 ｜ v1: 2026-12-03 ｜ 主分类: cs.CV ｜ 证据边界: 基于摘要与 abs 页，未精读全文。

## 核心速览

- **研究主题**：前馈式多视图几何 Transformer 的稀疏注意力加速——全局注意力的二次复杂度是长序列瓶颈，已有块稀疏方法把 token 拍平成 1D 并只用平均值代表块，忽视 2D 空间布局、块内显著性变化与层间敏感度差异。
- **一句话总结**：MosaicAttention 用 2D 平均池化 + 最大池化的双重池化表示做块路由（理论依据：平均池化保留区域平均注意力 logit、最大池化捕捉区域内互补变化，二者组合是 2D 区域 token 交互的粗粒度代理），经 dense value-weighted output 校准块重要性、按块重要性与层间稀疏化敏感度分配计算预算；128 视图下 50% 稀疏度实现 2.81× 端到端加速且性能保持竞争力。

## 研究背景与动机 (Background & Motivation)

多视图几何 Transformer（相机位姿+场景几何估计）靠全局注意力整合跨视图信息，输入视图一多，注意力二次成本成为瓶颈。块稀疏注意力是自然的解法，但已有做法有三个缺陷：（1）把 2D 视觉 token 拍平成 1D 序列，破坏空间结构；（2）每个块只用平均统计量代表，块内的显著变化被抹平；（3）所有层用同一稀疏度，而各层对块移除的敏感度不同。作者从理论上论证：平均池化与最大池化分别捕捉区域 attention logit 的均值与互补变化，二者组合是 token 级交互在 2D 区域上的可靠粗代理——这就是"双池化"设计的依据。

## 核心方法与创新点 (Methodology & Innovations)

1. **空间结构化的 2D 双池化表示**：同时用 2D average-pooling 与 max-pooling 表示每个视觉区域（块），保留空间布局信息。
2. **理论支撑的组合代理**：平均池化 ≈ 区域平均 attention logits 的保持者；最大池化 ≈ 区域内互补变化的捕捉者——组合二者作为 token 级交互的粗粒度代理，避免把 2D 拍平成 1D。
3. **dense value-weighted output 校准**：用 dense 的 value 加权输出校准块重要性估计，缩小粗代理与真实重要性的差距。
4. **层敏感感知的预算分配**：按块重要性与"层间稀疏化敏感度"共同分配各层计算预算——不再对所有层一刀切稀疏度。

## 实验设计与结果 (Experiments & Results)

- **设置**：多个几何 Transformer 与 3D 预测任务。
- **关键数字**：**128 输入视图**下，**50% 稀疏度**实现最高 **2.81× 端到端推理加速**，性能保持竞争力（competitive accuracy-efficiency trade-offs）。

## 局限性与未来展望 (Limitations & Future Work)

- 双池化是静态代理：对突发显著区域（小物体、遮挡边界）的捕捉弱于动态/token 级方法；池化窗口大小的敏感性未报告。
- 50% 稀疏度是单一报告点；更激进稀疏度（75%–90%）下的退化拐点未知。
- 只针对几何 Transformer 验证；向通用 ViT/DiT 迁移时 value-weighted 校准的通用性未确认。

## 学术启发 (Takeaways for My Research)

1. **"双池化代理"的理论论证方式**值得学习：块级稀疏Attention 的重要性估计常被当作工程启发式，本文给出均值保持+极值捕捉的组合理论——为自己的方法写理论 justification 时是可模仿的模板。
2. **层间敏感度差异化预算**是稀疏化方法的通用增强：对 LLM 的 KV 稀疏注意力（H2O/SnapKV 类）同样适用——各层对 token 丢弃的敏感度差异大，统一稀疏度次优。
3. 2D 空间结构先验在多视图/多相机场景的块划分中应显式保留，这与 DriveSink 的跨视角重要性互补——一个是空间布局、一个是跨视角语义。
