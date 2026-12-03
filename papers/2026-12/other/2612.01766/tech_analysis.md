# Measured Once: How Far Do Visual-Token Reduction Speedups Travel Across Hardware?

- **arXiv ID**：2612.01766
- **论文标题**：Measured Once: How Far Do Visual-Token Reduction Speedups Travel Across Hardware?
- **作者**：Ahad、Rizvi、Tahir 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 13:13:19 UTC，即北京时间 2026-12-01 21:13:19
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01766

## 1. 核心速览

- **研究主题**：视觉 token 削减方法的跨硬件实测：已发表效率数字只是“一个实现、一台机器、一个时刻”的测量，精度复现率与内存可行性存在系统性落差
- **一句话总结**：7 个已发表方法官方代码在 6 硬件平台（A100/RTX 3090/4060 Ti/3060/Jetson Orin Nano 8GB/QCS6490 NPU）统一环境统一 harness 重测：同一未剪枝模型在租来 A100 上不同容器端到端延迟差 2.7×；可设 token 预算的 15 个案例中 14 个精度损失复现（2.0 F1 内），而需适配的 6 个案例 0 个复现（发表损失比实测大 12-32 分且逐论文照抄）；某方法选择步骤需 9.0 GiB 临时内存（重排同样算术只需 1.3 GiB）；桌面 GPU 上 576→64 token 剪枝对 32 token 回答省 7-27%、一词回答省 43-57%

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：视觉 token 削减方法的跨硬件实测：已发表效率数字只是“一个实现、一台机器、一个时刻”的测量，精度复现率与内存可行性存在系统性落差。论文摘要要点如下：

> Visual-token reduction methods for vision-language models claim to prune or merge most image tokens without hurting accuracy, promising substantial inference speedups. We re-measured seven published methods from their official code releases on up to six hardwa……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 统一软件环境与 benchmark harness，跨 6 平台 4 硬件类重测官方代码
2. 阶段级计时（prefill/decode 分离）定位收益来源
3. 设备条件成本模型：检验排名跨精度/方法/模型实现/硬件的可迁移性
4. 离散 token 选择的跨 run/跨 GPU 发散性测量

## 4. 实验设计与结果 (Experiments & Results)

- 同一未剪枝模型在 A100 不同容器端到端延迟差 2.7×（主要在 host-bound decoding）——发表数字不可迁移
- 精度复现：14/15（有 token 预算接口）vs 0/6（需自行适配）——后者发表损失被夸大 12-32 分并在论文间照抄
- 实现决定可行性：9.0 GiB vs 1.3 GiB 临时内存（同一算术的重排）；8GB Orin Nano 上未剪枝 4-bit 模型无干净运行
- 收益依赖答案长度：32 token 回答省 7-27%，一词回答省 43-57%（同阶段计时重算）
- 离散 token 选择跨 run/GPU 发散但聚合精度稳定；成本模型排名跨精度/方法迁移，但不跨模型实现，且在 A100 上不成立

## 5. 局限性与未来展望 (Limitations & Future Work)

- 仅覆盖有官方代码的 7 个方法，无代码方法无法重测
- 硬件平台仍有限（6 个），结论外延需谨慎
- 未提出新压缩方法——纯评估研究
- Orin Nano 上部分方法无干净运行，边缘数据缺失

## 6. 学术启发 (Takeaways for My Research)

1. 效率数字必须 measure-then-select：在目标硬件上逐阶段快速实测，而非引用发表值
2. 实现重排可省 7 倍临时内存（9.0→1.3 GiB）——可行性由实现而非数学决定
3. 答案长度决定剪枝收益（7-27% vs 43-57%），benchmark 要按 workload 形态报告
4. 发表精度损失在论文间照抄且夸大 12-32 分——引用链不可信
