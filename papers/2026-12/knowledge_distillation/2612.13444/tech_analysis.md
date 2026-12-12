# DoZero: Tiny Portuguese Embedding Models Trained from Scratch

- **arXiv ID**: 2612.13444
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.CL
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 从随机初始化训练葡语超小嵌入模型（双教师双视图蒸馏）
- **一句话总结**: DoZero：从随机初始化+双教师双视图蒸馏训练 1.5M/7.5M 参数葡语嵌入模型，登顶 MTEB-BR 小模型榜。

## 方法要点

1. 单 MoE 编码器双输出视图：mean-pool 单向量（分类/聚类/相似度）+128 维 per-token 向量配 MaxSim late interaction（搜索）。
2. 两阶段训练：先在 80 万条去污染葡语文本上蒸馏 Qwen3-Embedding-8B 的单向量；再在最多 69 万条 LLM 合成查询-段落对（经教师往返过滤）上联合训练两视图，使用难负例与 ColBERT 教师蒸馏。

## 关键结果与一句话评价

1.5M/7.5M 参数模型在 MTEB-BR 上分别达 48.6/50.0 macro（8 个搜索任务路由到 MaxSim 视图时），登顶小模型榜。

一句话评价：DoZero：从随机初始化+双教师双视图蒸馏训练 1.5M/7.5M 参数葡语嵌入模型，登顶 MTEB-BR 小模型榜。
