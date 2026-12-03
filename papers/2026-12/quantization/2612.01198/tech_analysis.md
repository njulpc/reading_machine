# NeuroBlu Medication Insights Model: Expert-Reviewed LLM Pre-Annotation and Quantization for Efficient Medication Extraction from Clinical Notes

- **arXiv ID**：2612.01198
- **论文标题**：NeuroBlu Medication Insights Model: Expert-Reviewed LLM Pre-Annotation and Quantization for Efficient Medication Extraction from Clinical Notes
- **作者**：Kulkarni、Girdhari、Subramanian 等
- **领域分类**：quantization（量化）
- **v1 提交时间**：2026-12-01 07:42:39 UTC，即北京时间 2026-12-01 15:42:39
- **证据范围**：arXiv 摘要页与官方 PDF 全文（该论文未提供官方 HTML 全文，已用 pypdf 提取 PDF 文本核对数字）
- **原文链接**：https://arxiv.org/abs/2612.01198

## 1. 核心速览

- **研究主题**：精神科病历药物信息抽取模型（MedGemma-27B 微调）的高效部署：专家审核 LLM 预标注训练 + FP8/NVFP4 量化服务（NeuroBlu medication insights model）
- **一句话总结**：Hybrid（LLM 预标注+专家审核）等量下匹配人工标注（drug F1 0.875 vs 0.869，95% CI -2.4~+3.9）且在 changed drug status（+18.2）与 change reasons（+22.3）更优；FP8/NVFP4 把模型从 50.31GB 压到 27.03GB/16.62GB、吞吐提升 1.5×/2.1×；FP8 在 8 字段中 7 个达到 3 点 F1 边际非劣，NVFP4 仅 4 个非劣（change reasons 掉精度）

## 2. 研究背景与动机 (Background & Motivation)

大语言模型与多模态模型的权重、激活与 KV cache 占用决定了部署成本，量化用更低位宽近似浮点表示，是压缩中收益最直接、硬件友好度最高的路径。但位宽越低，量化噪声越显著：推理模型长链思考会放大误差累积，KV cache 在长上下文下成为内存与带宽瓶颈，多模态对齐还会被逐块误差扭曲。如何在校准数据、旋转预处理、误差校正与系统 kernel 之间协同，把精度损失压到接近无损，是当前量化研究的核心矛盾。

针对这一问题，本文聚焦：精神科病历药物信息抽取模型（MedGemma-27B 微调）的高效部署：专家审核 LLM 预标注训练 + FP8/NVFP4 量化服务（NeuroBlu medication insights model）。论文摘要要点如下：

> Medication information in psychiatric records, such as dose changes, reasons for change and side effects, is documented as free text. Fine-tuned language models can extract it, but expert or clinician annotation time and the cost of serving 27B-parameter model……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. MedGemma-27B 同一配方微调三种数据：Gold（522 人工标注）/Hybrid（522 LLM few-shot 预标注+专家审核）/Gold+Hybrid（2,571 注）
2. 配对 bootstrap 置信区间（按 note 配对）比较 F1，256-note Gold 测试集
3. BF16/FP8/NVFP4 三种精度服务 Gold+Hybrid，1,133 测试笔记，预设 3 点 F1 非劣边际检验
4. 八字段 JSON 药物 schema 输出（药物名、剂量变化、变更原因、副作用等）

## 4. 实验设计与结果 (Experiments & Results)

- Hybrid 标注吞吐 3.8 倍（标注 2,926 Hybrid notes 用时=778 Gold notes）
- Gold+Hybrid drug F1 0.912，8 字段中 7 个胜过 Gold-only
- FP8 非劣 7/8 字段；NVFP4 非劣仅 4/8 字段（change reasons 精度损失）
- 模型体积 50.31GB→27.03GB（FP8）→16.62GB（NVFP4），吞吐 1.5×/2.1×

## 5. 局限性与未来展望 (Limitations & Future Work)

- Gold 测试集小（256 notes），作者明确需更大独立测试集
- NVFP4 在 change reasons 字段损失精度——4bit 字段级风险
- 单中心精神科病历，向其他科室/机构迁移未验证
- FP8/NVFP4 需相应硬件 kernel 支持

## 6. 学术启发 (Takeaways for My Research)

1. FP8 是 27B 级抽取模型部署的甜点：体积近半、吞吐 1.5×、7/8 字段非劣
2. 专家审核 LLM 预标注 3.8 倍吞吐，且上下文依赖字段（变更原因/状态）反而更优
3. 非劣边际+配对 bootstrap 是医疗模型部署验收的严谨范式
