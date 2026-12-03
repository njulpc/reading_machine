# Direct, Proxy, or Joint? Tracing Compression-Induced Fairness Drift in LLMs with Harsanyi Interactions

- **arXiv ID**：2612.01009
- **论文标题**：Direct, Proxy, or Joint? Tracing Compression-Induced Fairness Drift in LLMs with Harsanyi Interactions
- **作者**：Zhang、Zhang
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 05:31:51 UTC，即北京时间 2026-12-01 13:31:51
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01009

## 1. 核心速览

- **研究主题**：压缩（量化/剪枝）LLM 在表格决策（再犯预测）上的公平性漂移追踪：用 Harsanyi 交互把输入属性当作合作博弈玩家，分解公平性变化的来源路线
- **一句话总结**：FairDrift 用四个 prompt/记录把公平性变化分解为敏感属性单独、任务属性代理（proxy）、两者联合三条路线；3 个 LLM 家族的 69 个精度合格模型-数据集对中 55% 呈现 proxy 漂移大于敏感漂移；group parity 几乎不动的模型仍翻转多达 9.7% 的全测试决策

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：压缩（量化/剪枝）LLM 在表格决策（再犯预测）上的公平性漂移追踪：用 Harsanyi 交互把输入属性当作合作博弈玩家，分解公平性变化的来源路线。论文摘要要点如下：

> Large language models (LLMs) are quantized or pruned before deployment, and a compressed model ships if its accuracy barely changes. For tabular decisions such as recidivism prediction, standard fairness tests do not close this gap: the same compressed model c……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. Harsanyi 交互：把公平性变化归因到属性组合（如 age×race）的博弈论分解
2. Pair Ledger：噪声控制的配对账本，精确定位造成变化的少数属性项，未变更模型上几乎零误报
3. 双 oracle 设计：swap-based 因果公平性测试（CFVR）与 group-parity 测试互补——证明 swap 测试看不到 proxy 路线
4. 案例：Llama-3.1-8B-Instruct 在 COMPAS（2,165 被告）上从 F16 到 3bit GGUF Q3_K_M（同一 llama.cpp 服务栈）

## 4. 实验设计与结果 (Experiments & Results)

- 69 对精度合格的模型-数据集组合中，55% 的 proxy 漂移大于 sensitive 漂移
- Llama-3.1-8B F16→Q3_K_M：CFVR 显著回归 ΔCFVR=+0.0517（相对 0.1566 参考基线 +33%），group parity 却几乎不动
- group parity 几乎不变的模型仍翻转多达 9.7% 的全测试决策
- Pair Ledger 在 55 配置注册表与来源审计中几乎零误报

## 5. 局限性与未来展望 (Limitations & Future Work)

- 仅验证表格决策场景（COMPAS 类），自由文本生成未覆盖
- 每记录 4 个 prompt 的审计成本较高
- Harsanyi 交互计算随属性数增长，可扩展性有限
- 公平性结论依赖 oracle 选择，不同定义可能不一致

## 6. 学术启发 (Takeaways for My Research)

1. 压缩模型验收不能只看精度与 group parity——决策翻转率（9.7%）与 proxy 漂移必须单独审计
2. 代理属性（任务属性代答敏感属性）漂移可超过敏感属性本身，swap 测试对此不可见
3. age×race 等属性交互项是漂移的常见根源，博弈论分解能定位它们
