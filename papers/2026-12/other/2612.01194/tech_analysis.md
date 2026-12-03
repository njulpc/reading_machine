# LiSC: Lesion-Size-Stratified Compression Analysis Shows Small Lesions Vanish While Dice Stays Flat in White Matter Hyperintensity Segmentation

- **arXiv ID**：2612.01194
- **论文标题**：LiSC: Lesion-Size-Stratified Compression Analysis Shows Small Lesions Vanish While Dice Stays Flat in White Matter Hyperintensity Segmentation
- **作者**：Lim、Kim、Park 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 07:41:59 UTC，即北京时间 2026-12-01 15:41:59
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01194

## 1. 核心速览

- **研究主题**：白质高信号（WMH）分割的模型压缩：用病灶大小分层召回揭示 Dice 相似系数掩盖的小病灶召回损失（LiSC 分析框架）
- **一句话总结**：1.98M→0.12M 参数（16 倍）时 DSC 仅降 0.016，但小病灶召回降 0.197——约 12 倍大的损失被 Dice 掩盖；四种压缩族+注意力变体在匹配参数预算下对比：去除 U-Net 最深层给出最高小病灶召回 0.479（与 4 倍大模型无显著差异、DSC 接近基线），但代价是 3.4 倍 MACs；匹配算力下召回增益被更低病灶精度抵消——WMH 压缩研究应同时报告病灶大小分层召回与 DSC

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：白质高信号（WMH）分割的模型压缩：用病灶大小分层召回揭示 Dice 相似系数掩盖的小病灶召回损失（LiSC 分析框架）。论文摘要要点如下：

> Deploying white matter hyperintensity (WMH) segmentation on machines without GPUs motivates model compression. When a 1.98 M-parameter U-Net is reduced to 0.12 M parameters, the Dice similarity coefficient (DSC) falls by only 0.016, but small-lesion recall fal……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 病灶大小分层召回分析（LiSC）：按病灶尺寸分层报告召回，揭示聚合指标掩盖的结构性损失
2. 四种压缩族（含均匀宽度缩放、去最深层等）+ 注意力变体在匹配参数预算（0.12M）下公平对比
3. 基线：2.5D U-Net（MONAI BasicUNet）五阶段通道 32-32-64-128-256，1.98M 参数、4.98G MACs/256×256 slice
4. 匹配参数与匹配算力双对照：区分参数效率与计算效率

## 4. 实验设计与结果 (Experiments & Results)

- 1.98M→0.12M：DSC -0.016 vs 小病灶召回 -0.197（约 12 倍差距，三种子均值）
- 小病灶占测试病灶数 36%（2,499 个）但体积不足 1%——DSC 对其几乎不敏感的原因
- 去最深层召回 0.479 为压缩族最高，与 4 倍大模型无显著差异，但 MACs 是均匀宽度缩放的 3.4 倍
- 匹配算力（1/4 参数）下，召回增益被更低的病灶精度抵消

## 5. 局限性与未来展望 (Limitations & Future Work)

- 单一任务（WMH 分割）与单一架构族（U-Net 变体），通用性未证
- 小病灶体积小，标注噪声影响大
- 2.5D 而非 3D（slice 厚 3mm 限制 through-plane 卷积收益），3D 可能不同结论
- 压缩族有限（未覆盖量化/蒸馏）

## 6. 学术启发 (Takeaways for My Research)

1. 聚合指标（DSC）可掩盖 12 倍大的分层损失——压缩评估必须带结构分层指标
2. 去最深层比均匀缩宽更保小病灶召回，但代价是 MACs——参数/算力要分开匹配
3. 稀有但关键目标（小病灶 36% 数量 <1% 体积）是压缩模型的盲区
