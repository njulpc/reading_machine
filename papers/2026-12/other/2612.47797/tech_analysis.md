# BrowSA: Semantic Aware Sparse Attention for Web Agents with KV cache packing

- **arXiv ID**: 2612.47797
- **v1 提交日期**: 2026-12-30（cs.CL）
- **分析级别**: 基础分析（other，Agent KV 缓存/稀疏注意力）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 浏览器 Agent 每步重读数万 token 序列化 DOM 的注意力浪费——利用网页固有语义边界做稀疏注意力。
- **一句话总结**: BrowSA 利用 HTML 等结构化格式自带的语义边界定义 chunk，用适配不等长 chunk 的校准分数进行筛选，并把选中 chunk 打包进物理 KV 页（选什么就取什么），decode 注意力延迟最多降 68% 且在 WebVoyager、GAIA、Online-Mind2Web 上成功率持平或更高。

## 方法要点

1. **语义边界 chunk 化**：直接复用网页/系统提示/动作历史的结构化边界，无需训练。
2. **不等长校准打分**：对长度不一的 chunk 做分数校准，避免长 chunk 占优。
3. **选择-放置协同（packing）**：评分单元与 kernel 取数单元一致，消除两层失配。

## 关键结果与一句话评价

decode 注意力延迟最多降低 68%，三个 Web Agent 基准任务成功率持平或超过稠密注意力。一句话评价："语义边界即稀疏单元"非常贴合 Web Agent 场景，选择-放置协同是工程上干净的设计。
