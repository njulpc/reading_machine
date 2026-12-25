# Understanding and Preventing KV Capacity Driven Metastability in Agentic LLM Serving

- **arXiv ID**: 2612.38927
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 19:53）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: agentic LLM 服务的 KV 容量亚稳态：突发负载把服务器推到 KV 存储容量极限引发性能塌陷与正反馈。
- **一句话总结**: 非 agentic 服务中活跃 KV 需求随负载超线性增长（GPU 显存利用率低也可能触顶）；agentic 服务中临时突发会把服务器推入"前缀 KV 逐出→后续调用重算→更拥堵"的亚稳态塌陷，RampMeter 用会话级 KV 需求估计做准入控制，两个生产 trace 上恢复近 90% 调用达 SLO。

## 方法要点

1. 建模：解码性能的解析模型，活跃 KV 需求随负载超线性增长；
2. 失效模式：KV 容量驱动的亚稳态（正反馈塌陷）；
3. 方案：RampMeter 会话级 KV 需求估计+准入控制。

## 关键结果与一句话评价

两个生产 agentic trace 上防止亚稳态塌陷、恢复近 90% 调用达 SLO。一句话评价：KV 缓存从"压缩对象"变成"容量规划变量"的系统研究，对 agentic 部署有实务价值。
