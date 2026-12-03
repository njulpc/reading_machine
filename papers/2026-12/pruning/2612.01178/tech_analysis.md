# Beyond Accuracy: Evaluating Evidence Preservation under Visual Token Pruning in MLLMs

- **arXiv ID**：2612.01178
- **论文标题**：Beyond Accuracy: Evaluating Evidence Preservation under Visual Token Pruning in MLLMs
- **作者**：Kim、Lim、Kim
- **领域分类**：pruning（剪枝）
- **v1 提交时间**：2026-12-01 07:30:03 UTC，即北京时间 2026-12-01 15:30:03
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01178

## 1. 核心速览

- **研究主题**：MLLM 视觉 token 剪枝的证据保持评估：超越聚合准确率与效率，将保留 token 与 scene-graph/OCR/object 标注对齐，检验剪枝是否保住了与正确预测相关的问题相关视觉证据
- **一句话总结**：用 token 数匹配的“恢复被剪证据 token vs 恢复非证据 token”对照实验检验证据丢失对剪枝致错的贡献：跨多种剪枝方法、token 预算与 MLLM，恢复证据带来的恢复远大于恢复同数量非证据，而相近任务准确率可掩盖截然不同的证据保持行为——证据保持应成为剪枝评估的补充指标

## 2. 研究背景与动机 (Background & Motivation)

模型剪枝通过移除冗余参数、专家或 token 来降低存储与算力，但在 LLM 时代面临新挑战：剪枝带来的损失往往被聚合指标掩盖，领域专门化、证据保持与任务精度之间的脱节使“剪多少、剪哪里、如何验收”成为开放问题。稀疏性还必须在真实硬件与解码流程中转化为实测收益，否则只是理论 FLOPs。

针对这一问题，本文聚焦：MLLM 视觉 token 剪枝的证据保持评估：超越聚合准确率与效率，将保留 token 与 scene-graph/OCR/object 标注对齐，检验剪枝是否保住了与正确预测相关的问题相关视觉证据。论文摘要要点如下：

> Multimodal large language models (MLLMs) achieve strong performance across vision--language tasks, but processing hundreds of visual tokens incurs substantial inference cost. Visual token pruning reduces this overhead, yet current evaluations mainly focus on a……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 证据标注对齐：将保留 token 与 scene-graph 标注（GQA）、OCR 标注（TextVQA）、object 标注（COCO-ObjExist）对齐，定义证据/非证据 token
2. token-count-matched 恢复实验：分别恢复被剪的证据与非证据 token（数量匹配），对比任务恢复量
3. 多剪枝方法（注意力基于、多样性基于、query-conditioned、学习型）、多预算（GQA K∈{64,128}，TextVQA/COCO-ObjExist K=64）、多模型（LLaVA-1.5-7B、Qwen2.5-VL-7B）
4. 分级证据丢弃分析与保留阈值敏感性分析

## 4. 实验设计与结果 (Experiments & Results)

- K=128 时注意力与多样性选择产生错误预测，query-conditioned 选择尽管证据保持不完整仍保持正确——准确率相同掩盖证据保持差异
- 恢复证据 token 的恢复量显著大于同数量非证据 token——证据丢失是剪枝致错的实质贡献因子
- 学习型剪枝的证据保持率：GQA 92.6-99.2%、TextVQA 75.0-95.8%、COCO-ObjExist 95.6-99.1%
- size-matched 随机集对照证实恢复增益来自证据本身而非 token 数量

## 5. 局限性与未来展望 (Limitations & Future Work)

- 证据标注成本高（scene-graph/OCR/object），不易扩展到新数据集
- 仅三个数据集两个模型，泛化性有限
- 恢复实验是诊断工具而非剪枝方法本身
- query-conditioned 选择为何能保证据未深入机制解释

## 6. 学术启发 (Takeaways for My Research)

1. 任务准确率相同的剪枝方法，证据保持行为可差异巨大——聚合准确率不足以验收剪枝
2. 证据保持应成为视觉 token 剪枝的补充评估维度
3. 证据丢失是剪枝错误的重要贡献因子，token-count-matched 恢复是有效的因果诊断手段
