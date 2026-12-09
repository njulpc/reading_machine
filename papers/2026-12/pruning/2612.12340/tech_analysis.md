# Residual-Aware Sparsification and Pruning: Protecting Principal Subspaces During Sparsification or Pruning

- **arXiv ID**: 2612.12340
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.LG（免训练稀疏化保护 / 低秩残差分解）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 剪枝与激活稀疏化的掩码会破坏线性层原始投影的主导奇异方向，RASP 用"低秩主成分保护 + 残差稀疏化"的免训练包装器把误差显式界住。
- **一句话总结**: 对每个目标矩阵分解 W = Lr + Rr，稀疏化只作用于残差（Lr + RrM 替代 WM），线性近似误差被残差奇异值尾部显式界定，50% 等效稀疏度下平均生成得分比 GRIFFIN/WANDA/TEAL 最高提升 7.33/7.93/2.10 分，配套稀疏+低秩修正 kernel 在 H100 投影基准上比稠密基线降延迟约 40–46%。

## 方法要点

1. **主成分保护分解**：W = Lr + Rr，掩码只施加于残差 Rr；提供由残差奇异值尾部控制的 rank-精度 trade-off 显式界。
2. **免训练即插即用**：作为稀疏化/剪枝方法的 wrapper，可与 GRIFFIN、WANDA、TEAL 等组合（TEAL+RASP 在 Gemma 2 9B IT 上四项生成基准反超稠密推理）。
3. **配套稀疏 kernel**：稀疏权重加载与低秩修正融合的自定义 kernel，使延迟收益真正落地（稠密 kernel 存算零值不加速的痛点）。

## 关键结果与一句话评价

- 50% 等效稀疏度下相对 GRIFFIN/WANDA/TEAL 平均生成得分提升最高 7.33/7.93/2.10 分（Llama/Gemma 系列）；Gemma 2 9B IT 上 TEAL+RASP 四项生成单项基准超过稠密推理；H100 投影基准延迟降 40–46%。
- **一句话评价**："保护主奇异方向、只稀疏残差"的视角简洁且界明确，是把数值线性代数直觉转化为压缩插件的好例子；对极低比特量化同样适用（保护方向对量化网格对齐亦有意义）。
