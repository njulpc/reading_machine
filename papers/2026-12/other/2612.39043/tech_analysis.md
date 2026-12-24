# SERESA: Selective Recurrence Restriction for State Space Duality Acceleration

- **arXiv ID**: 2612.39043
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 21:00）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-25
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要撰写；摘要未覆盖的细节以全文为准。

## 核心速览

- **研究主题**: Mamba-2 SSD 的选择性递推限制加速。
- **一句话总结**: SERESA 定义有效递推长度（ERL）量化各头贡献的时间滞后分布，发现多数 SSD 头集中于短滞后、长程递推只属于少数头且头间排序跨输入分布稳定（准静态），据此只对少数长程头保留完整递推以加速 prefill。

## 方法要点

1. 定义有效递推分布与期望滞后（ERL），量化 SSD 各头的时间依赖范围；
2. 实证发现头间 ERL 排序跨输入分布稳定（准静态递推结构）；
3. 选择性递推限制：只保长程头完整递推。

## 关键结果与一句话评价

针对 SSD 占 Mamba-2 prefill 延迟近 20%（尽管 FLOPs <5%）的失衡；摘要未给出具体加速比。证据边界：基于摘要。
