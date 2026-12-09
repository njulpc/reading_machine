# RecScale: Stack Less, Loop More for Parameter-Efficient Scaling in Sequential Recommendation

- **arXiv ID**: 2612.12107
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.IR（序列推荐 / 参数共享循环扩展）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 序列推荐通过加深 encoder 扩容时，计算深度与参数量同步膨胀；RecScale 问：保留性能需要多少独立参数化？
- **一句话总结**: 递归参数共享 + 深度特定低秩 specialization 解耦计算深度与独立块数；Amazon 四数据集上有效深度 16 时，2 块共享 × 8 次循环把 encoder 参数减约 87.5%，平均相对性能损失仅约 3–4%；加 specialization 后 HSTU 平均 NDCG@10 损失收窄到 0.94%，Mamba-2 反而 +1.50%，同时参数仍省 ≥57.7%/59.0%。

## 方法要点

1. **共享块 + 循环执行**：以 loop 换 depth，参数量与计算深度解耦。
2. **深度特定低秩 specialization adapter**：每次循环配低秩适配器补偿共享造成的表达损失。
3. **双架构实例化**：HSTU（注意力）与 Mamba-2（状态空间） jointly 从零训练共享权重与 adapter。

## 关键结果与一句话评价

- 深度 16：2 块 × 8 循环参数 −87.5%、性能损失约 3–4%；specialization 后 HSTU NDCG@10 损失 0.94%、Mamba-2 +1.50%。
- **一句话评价**：LoopLM 思想（见本日 2612.13385/12433）向推荐系统的迁移验证；"共享+低秩 specialization"配方简单可复用，是参数高效扩容的默认候选。
