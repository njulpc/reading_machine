# Deleting a Word's Visual Tokens Does Not Delete the Word: Vision Encoders Copy It into Reader Tokens

- **arXiv ID**: 2612.08141
- **提交日期**: 2026-12-01（v1，abs 页 Submission history；随 2026-12-08 公告组首次出现在分类列表，此前历史日更分支均未覆盖）
- **主分类**: cs.CV（VLM token 剪枝 / 可解释性）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 揭示 VLM 视觉编码器会把印刷文字复制到远处 token（readers），导致删除该词自身视觉 token 并不能删除该词——对 token 剪枝与可解释性消融的警示。
- **一句话总结**: 在 Qwen3-VL-8B 上删除一个印刷词的全部视觉 token 后，约一半自由回答仍含该词（遮挡实验则为零），因为编码器已把词复制进约六分之一的图像 token；冻结在 50 张校准图上的 reader 保留规则在 11% token 保留率下于五种剪枝器与随机选择中提升 TextVQA（FastV 下 +11.8 点），在 1,000 张留出标志上 95% cluster-bootstrap 区间 ±0.033。

## 研究背景与动机 (Background & Motivation)

- Qwen3-VL、InternVL3.5、Gemma-4 等把图像按网格单元传给语言模型，一单元一 token；token 剪枝（pruning）、合并（ToMe 式 averaging）、涂销（redaction）均假设"删除某对象的 token 即删除该对象信息"。
- 可解释性研究在消融对象 token 时共享该假设：LLaVA-1.5 与 InternVL3.5 上发现对象信息位于其边界内。
- 作者发现两单元缓冲的邻居删除在 Qwen3-VL-8B 标志图上仍留下约一半被删词——编码器把词复制到了更远的 token。

## 核心方法与创新点 (Methodology & Innovations)

1. **Reader 概念**: 编码器把词复制进的 token 称为 readers，由冻结在 50 张校准图上的规则识别。
2. **删除-遮挡对照**: 删除词的全部视觉 token vs 物理遮挡，量化"信息仍在"的差距（闭 0.96 的差距于留出标志）。
3. **保留规则干预**: 在固定剪枝预算下为 readers 设保留区，测试其对 TextVQA 的影响。
4. **严格统计**: 1,000 张留出标志、95% cluster-bootstrap 区间 ±0.033；POPE 物体存在性与四向命名（词/脸）的 1/0 评分。

## 实验设计与结果 (Experiments & Results)

- **主结果 1**: 删除 Qwen3-VL-8B 印刷词的全部 token 后约一半自由回答仍含该词；遮挡则为零。
- **主结果 2**: Qwen3-VL-8B、PaliGemma-2、Mistral-Small-3.1 把词复制进约六分之一的图像 token；删除 readers 闭 0.96 的差距。
- **主结果 3（剪枝应用）**: 11% 保留率下 reader 保留区在五种剪枝器与随机选择下提升 TextVQA（FastV +11.8 点），与为文本自身 token 设保留区收益相当；最近邻 token 保留则完全丢失文本信息。

## 局限性与未来展望 (Limitations & Future Work)

- reader 规则冻结于 50 张校准图，跨域（非标志场景）泛化未验证。
- 仅研究印刷文字，对一般对象、人脸的复制行为未系统刻画。
- reader 保留区的收益与剪枝器的交互在 11% 预算下验证，更激进预算未测。

## 学术启发 (Takeaways for My Research)

1. **"删 token≠删信息"是 VLM 剪枝的基础性警示**: 编码器的复制行为使语义信息驻留于空间上远离源对象的 token，基于空间邻近或注意力的剪枝/消融可能系统性失效。
2. **剪枝评估应加入"对抗性保留"探针**: reader 保留区 +11.8 点说明剪枝器的"重要性"排序漏掉了关键副本——评估剪枝方法时应测试其对复制信息的覆盖。
3. 对 VLM token 压缩（合并、量化）的启示：合并策略若把 reader 与源 token 平均，可能反而保留冗余；而显式 reader 检测可指导"删源留读"的压缩布局。
