# GraphGram: Compressing LLM Input Embeddings with Shared Spelling Graphs

- **arXiv ID**: 2612.07240
- **提交日期**: 2026-12-04（v1）
- **主分类**: cs.CL（词表嵌入压缩）
- **分析日期**: 2026-12-08

## 核心速览

- **研究主题**: 压缩 LLM 输入嵌入矩阵——利用拼写相近 token 共享子结构的特点，用图同构网络从 BPE 拼写图重构嵌入。
- **一句话总结**: GraphGram 保持 tokenizer 与解码器不变，把选中的稠密 ASCII/Latin 行换成"拼写图 + 图同构网络组合器"：Qwen3.8-27B 上选中行 35.5× 压缩，5 次独立训练的 held-out WikiText-103 平均困惑度仅 +7.0%；而 cosine 相似度更高的 CARVQ（残差量化+学习修正）反而困惑度更差（11.58 vs 10.96）——**相似度不等于下游保真**。

## 研究背景与动机 (Background & Motivation)

- 预训练 LM 为每个 token 存独立输入向量，但拼写相近的 token（如 jugar 拆分出的子词、带空格变体）共享大量结构——Qwen 系 tokenizer 基于 cl100k_base + 中文字词 + 数字逐位拆分，词表/嵌入表里冗余明显。
- 输入嵌入表随词表膨胀（大词表多语模型尤其），是端侧部署的固定内存税。
- 现有路线（如 CARVQ）用残差量化 + 学习修正压缩嵌入行，但按"行级 cosine 相似度"优化——这个代理指标与下游困惑度是否一致未经检验。

## 核心方法与创新点 (Methodology & Innovations)

1. **拼写图**：每个 token 的 BPE 拆分构成图，两个拼写共享"由相同有序部分构成的成分"时，其图复用该成分的隐表示——结构共享而非数值近似。
2. **图同构网络（GIN）组合器**：从拼写图组合出 token 的输入嵌入；tokenizer 与解码器冻结。
3. **选择性替换**：只替换选中的稠密 ASCII/Latin 行（非全表）。
4. **对照发现**：CARVQ 适配在同样行上 cosine 相似度更高（0.612 vs 0.369），但替换后 held-out 困惑度更差（11.58 vs 10.96）——行级相似度与冻结解码器下的下游保真 ranking 相反。

## 实验设计与结果 (Experiments & Results)

- **数字**：Qwen3.8-27B 选中稠密 ASCII/Latin 行 35.5× 压缩；WikiText-103 held-out 平均 PPL +7.0%（5 次独立训练）；GraphGram PPL 10.96 vs CARVQ 11.58。

## 局限性与未来展望 (Limitations & Future Work)

- +7.0% PPL 对多数应用仍偏大；压缩率-保真曲线的高保真端（<2%）未覆盖。
- 只对 ASCII/Latin 稠密行有效——中文等表意文字的"拼写结构"不成立，多语收益不均。
- 冻结解码器意味着输出侧（ tied embedding 模型）未处理；嵌入-输出 tying 时方法需重新设计。
- GIN 组合器本身有参数与计算成本，极低位场景（MCU）是否净赚未算。

## 学术启发 (Takeaways for My Research)

1. **"结构共享" vs "数值近似"**：GraphGram 用组合性（compositionality）替代量化，在嵌入这类"符号起源"的矩阵上比纯数值压缩更保真——压缩前先问矩阵的结构从哪来。
2. **代理指标陷阱**：cosine 相似度 ranking 与 PPL ranking 反转是压缩文献的常见坑（类似 06692 的 MAC≠延迟）——任何压缩方法的内部指标都必须用下游任务终审。
3. 35.5× 的压缩率说明大词表嵌入的冗余度极高，嵌入压缩与词表裁剪（vocabulary pruning）、嵌入因子化是同一战场的三个策略。
