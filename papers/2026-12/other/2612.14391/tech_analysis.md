# ASAP-3R: Towards Training-Free Extreme Sparsity in Geometric Foundation Models

- **arXiv ID**: 2612.14391
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 几何基础模型的免训练查询自适应 top-key 稀疏注意力
- **一句话总结**: ASAP-3R：查询自适应 top-key 稀疏注意力，5% 密度下 512 视图注意力最高 7.0× 加速。

## 方法要点

1. 分析发现几何基础模型注意力是查询特定的：每个 query 只关注自己的少数 top keys；top keys 重要、各 head 角色不同且被相似 query 共享。
2. 相似 query 聚类，让每个 query 只 attend 其簇的 top keys，免训练即得。

## 关键结果与一句话评价

DA3 与 VGGT-Ω 上 5% 密度下 512 视图注意力最高 7.0× 加速，精度与先前训练式方法 SOTA 或竞争。

一句话评价：ASAP-3R：查询自适应 top-key 稀疏注意力，5% 密度下 512 视图注意力最高 7.0× 加速。
