# The Relevance Trap: Self-Confirmation Drives Hallucination in Visual Token Pruning

- **arXiv ID**: 2612.34553
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 视觉 token 剪枝的"自确认"失效模式：高相关性选择本身会诱发幻觉，SHARP 集中度自适应恢复互补上下文。
- **一句话总结**: 相关性剪枝会"自确认"出幻觉：64 token 时 F1 持平但假阳性翻倍，SHARP 用互补上下文救场。

## 方法要点

1. 发现反直觉失效模式"自确认"：即使被查询物体不存在，高相关性 token 也可能捕捉查询对齐线索而更宽场景上下文被丢弃，证据偏向被查询前提，模型确认前提而非验证它，把 grounded negative 变成幻觉 positive。
2. 该失效随相关性集中到更小 token 子集而加剧，但聚合指标能掩盖它：64-token 预算下相关性剪枝 F1 与全 token 模型持平，false positive 却几乎翻倍。
3. SHARP：免训练、集中度自适应的剪枝方法，恢复互补上下文并衰减主导的查询对齐线索，降低假阳性幻觉而不把错误简单推向遗漏。

## 关键结果与一句话评价

SHARP 在降低幻觉假阳性的同时不把误差转向遗漏；作者呼吁剪枝方法逼近全 token 聚合性能时，应分别报告并应用相关地控制两类错误。

一句话评价：相关性剪枝会"自确认"出幻觉：64 token 时 F1 持平但假阳性翻倍，SHARP 用互补上下文救场。
