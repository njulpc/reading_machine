# Good Readers Can Be Poor Writers: KV Cache Reuse in Looped Language Models

- **arXiv ID**: 2612.41143
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 23:39）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: 循环语言模型的 KV 缓存复用：每层循环 R 次每 token 都写 KV，被丢弃的 pass 也会改变后续写入——读写能力解耦。
- **一句话总结**: 循环 Transformer 每 pass 读写 KV，读得好不等于写得好（丢弃的 pass 也塑造后续写入）；本文分析循环 LM 的 KV 缓存复用中"读者-写者"能力的错配。

## 方法要点

1. 对象：looped LM 的跨 pass KV 复用；
2. 现象：读能力与写能力解耦（good readers can be poor writers）；
3. 性质：机理分析。

## 关键结果与一句话评价

基于摘要：揭示循环 LM 缓存复用的读写错配；具体数值需查全文。一句话评价：循环架构特有的缓存现象，对 looped LM 压缩/复用设计有警示。
