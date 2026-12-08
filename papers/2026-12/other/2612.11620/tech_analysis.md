# What Learned KV-Cache Compensation Actually Repairs

- **arXiv ID**: 2612.11620
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.LG（KV 缓存补偿机制分析）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 学习式 KV 缓存补偿（CalKV）究竟修复了什么：为什么免训练补偿失败，以及两个简单统计量的校正+联合校准的作用机制。
- **一句话总结**: 免训练补偿失败的原因：压缩缓存上注意力分布偏移，免训练统计量严重失真（3.1/3.2）；CalKV 校正两个简单统计量（4.1）+联合校准（4.2）+更大替代方案：循环状态（4.3）；实验含预注册（registration 2/3/5/8）：CalKV 在 CAKE 5%/10% 预算、Qwen3-0.6B 上通过；RULER 16K（两对配置更优）、8K（registration 2）；RazorAttention 32K 通过；机制对照（registrations 2/5）、保留 vs 驱逐证据（registration 5）、CalKV+adapter（registration 5）均报告；联合校准还把已发表补偿方法 LESS 在其逐层拟合之外再改进 0.34 nats（registrations 2/8）；输出校正承载主要增益（5.3）。

## 研究背景与动机 (Background & Motivation)

- KV 压缩（量化/驱逐）引入误差，补偿方法试图事后修复；但"补偿实际修复了什么"缺乏机制分析。
- 免训练补偿失败：压缩缓存的注意力与统计量已偏移，基于原始分布的校正无效。

## 核心方法与创新点 (Methodology & Innovations)

1. **失败机制诊断（3 节）**: 压缩缓存上的注意力分布偏移+免训练统计失真。
2. **两统计量校正（4.1）**: 最小充分校正集。
3. **联合校准（4.2）**: 跨层联合而非逐层。
4. **预注册多实验**: registrations 2/3/5/8 全报告（含机制对照）。

## 实验设计与结果 (Experiments & Results)

- **通过项**: CAKE 5%/10%（Qwen3-0.6B）、RazorAttention 32K、RULER 多长度。
- **机制**: 输出校正承载增益；联合校准超 LESS 0.34 nats。
- **对照**: 保留 vs 驱逐证据、CalKV+adapter 组合。

## 局限性与未来展望 (Limitations & Future Work)

- 限于分析的学习式补偿家族，其他补偿（旋转、码本）的机制可能不同。
- 两统计量校正的最小性（是否充分必要）依赖预注册证据链。
- 4.3 循环状态替代方案的对比规模未展开。

## 学术启发 (Takeaways for My Research)

1. **"先诊断失效机制，再设计补偿"**: 免训练补偿失败的根因是统计量失真——压缩方法的事后修复必须先校正"被压缩改变的统计量"，而非原始统计量。
2. **预注册+机制对照**是压缩机制论文的高标准方法论：registrations 2-8 全数报告，含阴性对照。
3. 对 Qwen3-0.6B 复现的直接价值：CAKE 5%/10% 已在 Qwen3-0.6B 上验证，本机可低成本重跑校准管线。
