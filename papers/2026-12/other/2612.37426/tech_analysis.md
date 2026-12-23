# Beyond the Smoothness-Recall Paradox: Dual-Regime Composable NTK Memory for Long-Context Transformers

- **arXiv ID**: 2612.37426
- **提交日期**: 2026-12-23（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-24
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 双域可组合 NTK 记忆：平滑-召回悖论的理论刻画与按谱集中度分头的闭式解。
- **一句话总结**: Duo-NTK：把"静态压缩算子为何保不住逐字召回"证明清楚，再给出按 head 分域的闭式解法——理论密度极高。

## 方法要点

1. 理论：rank-D_eff 静态 NTK 算子在扩散 query 上余弦相似 1−O(1/M)，但对逐字查找有不可约 Ω((1−D_eff/M)Var(V)) MSE——passkey 召回归零；RoPE 下 token 池化与 SO(2)^{d/2} 旋转不对易，引发协变量偏移与高频 Dirichlet 核抵消。
2. Duo-NTK：精确分块 LSE 幺半群上的免训练闭式双域记忆，六个主流 KV 压缩范式是其边界退化；固定预算下后验重建风险最小化把 head 按谱集中度二分。
3. ~65% 扩散流式 head 编译为零 KV 槽 Cholesky NTK 算子（后缀目标 RoPE 位闭式 Wiener 收缩）；~35% 检索 head 集中未平均的 ridge-leverage 张成锚 + Top-k 块 LSE 路由。
4. 理论保证：块数无关的分块误差界与闭式 Wiener 最优性。

## 关键结果与一句话评价

Qwen2.5-1.5B/7B 与 Llama-3.1-8B × LongBench/RULER(4K-16K) × 12 基线：Duo-NTK 8.0× 在 7B/8B 双模型 LongBench 第一（32.45/34.99）；Llama-3.1-8B 16K RULER 召回 75-90%，活跃解码槽少 3.6-9.0×。

一句话评价：Duo-NTK：把"静态压缩算子为何保不住逐字召回"证明清楚，再给出按 head 分域的闭式解法——理论密度极高。
