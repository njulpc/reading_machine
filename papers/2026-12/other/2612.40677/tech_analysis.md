# TorchSpec: A Framework for Disaggregated Speculative Decode Training

- **arXiv ID**: 2612.40677
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 17:41）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 投机解码草稿模型的解耦训练框架：EAGLE-3/DFlash 等需要目标模型每个 token 的隐状态，TorchSpec 解耦该依赖。
- **一句话总结**: 流行草稿训练算法（EAGLE-3、DFlash）需要目标模型全量前向的隐状态，成本高；TorchSpec 提供解耦（disaggregated）的投机解码训练框架降低该成本。

## 方法要点

1. 痛点：草稿训练绑定目标模型前向；
2. 方案：解耦式训练框架；
3. 生态：PyTorch 系训练基础设施。

## 关键结果与一句话评价

基于摘要：训练成本下降；数值需查全文。一句话评价：投机解码的训练侧基建，补全了该方向的工程闭环。
