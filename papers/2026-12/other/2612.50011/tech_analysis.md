# Blind Drift: Visual Token Compression Pushes Video-LLMs Toward Answering Without Seeing

- **arXiv ID**: 2612.50011
- **v1 提交日期**: 2026-12-31（cs.CV）
- **分析级别**: 基础分析（other，视觉 token 压缩）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 视频 token 压缩的隐性退化——准确率不变不代表模型还在"看"视频。
- **一句话总结**: 论文定义 Blind Drift：压缩使模型预测与表征向"不看视频的 Blind 基线"靠拢，准确率因得失相抵而虚高；提出 V-Sense（用全模型答案对 per-token 注意力偏置的梯度蒸馏出的轻量问题感知选择器）在压缩前保留重要视觉 token；并构建 MustSee 基准（只保留必须看视频才能答对的问题）；Qwen2.5-VL-7B 与 LLaVA-Video-7B 上 V-Sense 同预算 SOTA，MustSee 上超最强前法 4% 以上。

## 方法要点

1. **Blind Drift 诊断**：比较压缩模型与 Blind（无视频）模型的预测/表征距离作为压缩质量指标。
2. **V-Sense**：梯度蒸馏的 token 选择器，冻结 Video-LLM 提前运行。
3. **MustSee 基准**：只含"必须看视频"的问题，暴露准确率虚高。

## 关键结果与一句话评价

多视频 QA 与时间 grounding 基准同预算 SOTA；MustSee 超最强方法 >4%。一句话评价：与量化审计（49790/47715）同构的批判——聚合指标掩盖能力退化；Blind Drift 指标与 MustSee 基准应成为视频压缩的标准评测组件。
