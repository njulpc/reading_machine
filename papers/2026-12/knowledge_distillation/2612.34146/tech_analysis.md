# REPRISE: Efficient Long-Context Diffusion Inference via Distillation through Reused KV Caches

- **arXiv ID**: 2612.34146
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computation and Language (cs.CL)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 双向扩散语言模型的 KV 复用蒸馏：选择性重放让后续损失训练 prompt-cache 构建。
- **一句话总结**: REPRISE：选择性重放让稀疏+cache 复用的扩散学生 5.05× 加速还涨 8.59 分，显存只要 1/4~1/2。

## 方法要点

1. 双向扩散语言模型生成中反复重算长 prompt 的 KV，代价高；稀疏注意力与 cache 复用可降本，但需让模型适配近似状态以保生成质量。
2. REPRISE：把冻结稠密教师蒸馏到用稀疏注意力 + 复用 cache 的学生；选择性重放利用生成刷新（覆盖历史生成 KV）的特点，只重建被选中预测所需的 cache 计算，让后续损失训练 prompt-cache 构建。
3. 推理结合稀疏 prompt 注意力与分离的 prompt/生成刷新调度。

## 关键结果与一句话评价

UltraLLaDA-8B 在 RULER 32K 与 LongBench V1 子集上对 Dual Cache 分别取得 5.05×/1.55× 整代加速，RULER 得分 +8.59；固定轨迹、相同选中损失的 matched later-block 测试中，选择性重放以仅 8.7–17.6% 的更新时间与 22.4–46.6% 的峰值显存匹配 activation-checkpointed 全历史重建的梯度。

一句话评价：REPRISE：选择性重放让稀疏+cache 复用的扩散学生 5.05× 加速还涨 8.59 分，显存只要 1/4~1/2。
