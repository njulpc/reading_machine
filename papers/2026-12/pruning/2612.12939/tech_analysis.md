# Beyond the Calibration Window: Memory-Length-Aware State Pruning for Linear Attention

- **arXiv ID**: 2612.12939
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.CL（线性注意力状态剪枝 / 校准窗偏差修正）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 线性注意力剪 recurrent state 通道时，Fisher 重要性在有限校准窗内会系统性低估"记忆长度远超窗口"的 head，导致检索性能崩溃。
- **一句话总结**: Corrected Fisher 用每 head 记忆长度与校准窗长度做截断模型修正，保留 head 内通道排序、只修正跨 head 分配；Gated DeltaNet 1.3B 上仅用 2K token 校准即达到 Fisher 32K 窗的检索水平并超过带恢复微调的 DRRQR，30% 保留率下 A100 batch 256 端到端解码加速 2.03×。

## 方法要点

1. **校准窗偏差诊断**：逐 head 容量分配决定剪枝质量；记忆长度 >> 校准窗的 head 被 Fisher 低估——该偏差在检索任务显形，在困惑度/零样本精度中基本被掩盖。
2. **截断模型修正**：估计窗口内可见的时间贡献比例，跨 head 修正重要性，head 内通道排序不变。
3. **跨机制迁移**：同一修正思路可迁移到循环状态量化与混合模型（Qwen3.5-2B）。

## 关键结果与一句话评价

- Gated DeltaNet 1.3B：2K 校准 ≈ Fisher 32K 窗检索性能，优于 DRRQR+恢复微调；30% keep ratio 下 A100 端到端解码加速 2.03×（batch 256）；混合模型 Qwen3.5-2B 上检索同样改善。
- **一句话评价**：这是"用测量模型诊断评估指标盲区"的典范——困惑度不敏感不等于无损，按 head 记忆特性分配剪枝预算是线性注意力部署的必要细节。
