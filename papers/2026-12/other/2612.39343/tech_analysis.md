# FlashAdapter-KV: Post-Training Cross-Layer Latent Indexing for SSD-Based Sparse Attention Serving

- **arXiv ID**: 2612.39343
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 23:26）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: SSD 稀疏注意力服务的跨层 INT4 潜在键索引。
- **一句话总结**: 把压缩轴从"跨头坍缩键"翻转为"保头的跨层分组共享 INT4 锚点潜在键"，解决直接蒸馏跨头键导致的 Minority Spike-Head 饥饿悖论（82.44% 漫射注意力召回但 RULER-32K 多针检索崩到 46.0%）。

## 方法要点

1. 保头的跨 M 层分组共享 INT4 锚点潜在键，替代单共享键头的跨头坍缩；
2. 零初始化 Pre-RoPE 有符号 w=4 软探针池化；
3. 复数降秩回归（CR3）后训练校准。

## 关键结果与一句话评价

历史 KV 卸载到 NVMe SSD 的解码关键路径上隐藏随机读延迟；对照 naive 蒸馏键的检索崩溃（46.0%），该方法保持检索能力。证据边界：基于摘要，完整指标表需查全文。
