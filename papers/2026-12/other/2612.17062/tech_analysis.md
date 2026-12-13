# From Contrastive Embeddings to Generative Manifolds: Vocabulary-Free Output Heads for Small Language Models

- **arXiv ID**: 2612.17062
- **提交日期**: 2026-12-11（v1，abs 页 Submission history）
- **主分类**: cs.CL
- **分析日期**: 2026-12-14
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: SLM 输出头压缩：用冻结对比语义流形替换词表嵌入/解嵌入矩阵。
- **一句话总结**: IsoLM：冻结语义流形+白化/残差适配器干掉词表矩阵，4.77M 打 22M，罕见词 PPL 三个数量级的改善最抢眼。

## 方法要点

1. 动因：大词表 SLM 把 50%–94% 参数耗在 (V×d) 的嵌入与解嵌入矩阵上，既膨胀体积又饿死罕见尾词。
2. IsoLM 用从对比编码器（google/embeddinggemma-2）抽取的冻结语义流形替换自由词表查找表；针对对比向量坍缩进各向异性窄锥的问题，加入 float32 ZCA 白化+L2 球面归一化、可学习 logit 温度、轻量残差适配器与嵌入条件偏置 MLP，把静态几何变成"生成流形"。
3. 附加结构：InOutStruct（结构化输入输出）与 HybridLex（rank-32 词表残差）两个变体在参数与精度间取舍；支持免训练的动态零样本 OOV 编码。

## 关键结果与一句话评价

TinyStories（1M–180M tokens，V=24k）：4.77M 参数的 IsoLM Pure 2L 全面超过 4.6× 大的 22.00M Scratch 2L——验证 PPL 5.53 vs 5.60、top-1 58.25% vs 57.57%、罕见词 PPL 21,440.8 vs 32,060,876.2（好 1495×）。WikiText-103（V=100k，40M tokens）：Pure IsoLM 固定 4.77M 参数（比 80.44M Scratch 小 16.9×）top-1 反而更高（32.67% vs 31.94%）、罕见 PPL 好 75.5×；HybridLex32（16.66M）以 2.6× 更少参数在官方测试集 PPL 47.14 vs 54.37 超过 Scratch。BLiMP 6 项句法准确率从 Scratch 54.3% 提升到 Pure 70.0%、HybridLex32 76.5%。

一句话评价：IsoLM：冻结语义流形+白化/残差适配器干掉词表矩阵，4.77M 打 22M，罕见词 PPL 三个数量级的改善最抢眼。
