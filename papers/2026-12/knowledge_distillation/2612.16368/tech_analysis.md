# ResiSight: Adapting Decoders to Visual Token Compression via On-Policy Self-Distillation

- **arXiv ID**: 2612.16368
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 视觉 token 压缩下的 VLM 解码器自适应：带"证据依赖感知"调控的 on-policy 自蒸馏。
- **一句话总结**: ResiSight：用教师双视图分歧给蒸馏"称重"，是缓解视觉压缩幻觉的优雅调控机制。

## 方法要点

1. On-policy self-distillation (OPSD) 用能看到全部视觉 token 的教师监督学生自身生成，但教师目标可能依赖已被丢弃的 token 而教出幻觉。
2. ResiSight 让同一教师分别在"全视觉 token"与"仅保留 token"两种视图下查询同一学生前缀，两视图的差异即对移除证据的依赖度。
3. Cross-Budget Compatibility Gate (CBCG) 把视图分歧转成对全视图监督的软权重；Paired Hellinger Rescue (PHR) 把蒸馏聚焦到图像真正稳定的响应位置。
4. 一个解码器适配多个 token 预算，训练时无需见到所有推理期排名策略。

## 关键结果与一句话评价

Qwen3.5-9B 在 11.1% token 保留率下超过压缩模型与六个训练型基线（含训练中未见的 FastV/PyramidDrop 排名）；1% 保留率下在三个人工幻觉基准上改善 OPSD，更少肯定不存在物体。

一句话评价：ResiSight：用教师双视图分歧给蒸馏"称重"，是缓解视觉压缩幻觉的优雅调控机制。
