# BlackHoleMerge: Content-Adaptive Visual Token Compression from Within Document Parsing VLMs

- **arXiv ID**: 2612.33950
- **提交日期**: 2026-12-21（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-23
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 文档解析 VLM 的内容自适应 token 压缩：ViT Key 向量 L2 范数作免标注密度信号驱动黑洞式折叠。
- **一句话总结**: BlackHoleMerge：ViT K 范数是免费的页面密度信号，黑洞式折叠拿到近 70% 压缩且 OCR 近无损。

## 方法要点

1. 高分辨率文档页内容极不均匀：文本/公式/表格承载大部分语义，空白页边与背景占大面积；固定下采样、token 剪枝、固定比例合并都忽视密度异质性或干脆丢弃 token，高压缩率下细粒度 OCR 受损。
2. 关键观察：预训练文档解析 VLM 的内部表示自带免标注密度信号——ViT Key 向量的 L2 范数反映每页区域的文本与结构密度。
3. BlackHoleMerge 把该信号直接转为视觉编码器内的压缩决策：文本/结构稠密区域保细粒度，空白冗余区域被"折叠"进信息 token（压缩而非丢弃）；随后训练模型适配缩短的视觉序列；动态重分配视觉预算，无需外部检测器或预定义压缩率。

## 关键结果与一句话评价

OmniDocBench v1.6 上多个端到端 OCR backbone 实现近 70% 平均视觉 token 压缩且解析精度相对未压缩模型近无损。

一句话评价：BlackHoleMerge：ViT K 范数是免费的页面密度信号，黑洞式折叠拿到近 70% 压缩且 OCR 近无损。
