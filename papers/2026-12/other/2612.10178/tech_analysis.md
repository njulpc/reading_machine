# Prefill Does Not Need the Full FFN

- **arXiv ID**: 2612.10178
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.CL（预填充 FFN 剪枝 / 层自适应宽度）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 预填充阶段不需要完整 FFN：层自适应宽度分配（SlimPrefill），用预算惩罚训练每层宽度比 ρ(l)。
- **一句话总结**: SlimPrefill 给每层分配预填充宽度比 ρ(l)∈[0,1]，训练目标 L = L_LM + λR（R 预算惩罚）；实验显示评估模型 37.5-50% 的 FFN 容量可在预填充移除（即便早期层）；对 8K token 提示，窗口 ω=64 <1% 提示长度，S_FFN≈1−ρ̄；总加速 S_total = S_FFN·C_FFN-full/(C_FFN-full+C_proj+C_attn)，Speedup=1/(1−S_total)；top-k 稀疏注意力的打分成本 γd_qP²（γ=0.2，源自 DeepSeek-V3.2 key-selection 配置）。

## 研究背景与动机 (Background & Motivation)

- 预填充计算中 FFN 占大头；先前工作完全跳过最后约 37.5% 层的 FFN（POP-FT）；均匀分配作为参考。
- 观察：不同层对预填充的重要性不同，且 SwiGLU 三投影同中间维度等比缩减。
- 训练技巧：每序列采 K 个位置作 prompt 边界（数据效率、多提示长度暴露）；next-token CE 应用于每段 Δ 位置。

## 核心方法与创新点 (Methodology & Innovations)

1. **层自适应宽度比 ρ(l)**: 可学习逐层 FFN 宽度。
2. **预算惩罚训练**: L = L_LM + λR。
3. **多段采样**: K 个 prompt 边界/序列，暴露不同提示长度。
4. **理论加速公式**: 含 FFN、投影、注意力、top-k 打分成本的统一口径。

## 实验设计与结果 (Experiments & Results)

- **核心发现**: 37.5-50% FFN 容量可在预填充移除（含早期层）。
- **图 1**: 学习到的层自适应分配（保留宽度 62.5%）。
- **加速口径**: S_FFN≈1−ρ̄（ω≪提示长度时）。

## 局限性与未来展望 (Limitations & Future Work)

- 学习 ρ(l) 的稀疏正则与收敛稳定性未详报。
- 37.5-50% 的跨模型一致性（哪些模型更耐剪）未分析。
- 与 KV 压缩、稀疏注意力的联合（预填充三手段叠加）未做。

## 学术启发 (Takeaways for My Research)

1. **"预填充-解码不对称"利用不足**: 预填充可剪 37.5-50% FFN 而解码不可——阶段感知压缩是被忽视的维度（对照 MFlashKV 的 prefill/decode 分离、GreenLLM 的分阶段 DVFS）。
2. **层自适应分配的 learned 版**: 均匀分配与 POP-FT（截断式）都非最优，学习 ρ(l) 的发现（早期层也可剪）修正了"浅层必须保"的直觉。
3. 统一加速公式（含 top-k 打分 γd_qP²）提示：稀疏注意力的索引成本必须计入总账，γ=0.2 是实用的估计值。
