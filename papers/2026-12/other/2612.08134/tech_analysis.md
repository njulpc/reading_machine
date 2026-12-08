# Locating Visual Information in Hybrid Linear-Attention Vision-Language Models: Training-Free Interventions on the KV Cache, Recurrent State and Convolution Cache

- **arXiv ID**: 2612.08134
- **提交日期**: 2026-12-01（v1，abs 页 Submission history；随 2026-12-08 公告组首次出现在分类列表，此前历史日更分支均未覆盖）
- **主分类**: cs.CV（混合线性注意力 VLM 记忆干预）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 在 Gated DeltaNet 混合线性注意力 VLM（Qwen3.5）中定位视觉信息驻留的记忆介质（视觉 KV 行、循环状态、卷积缓存），指导 token 剪枝与 KV 压缩的安全边界。
- **一句话总结**: 在 Qwen3.5-0.8B 上于最后一张图像 token 后单次干预记忆：删除视觉 KV 行后三个阅读任务最多残留 7% 图像增益（POPE 53%）；删除循环状态残留 66-97%；两种记忆读取后对精度鲁棒——4-bit KV + 6-bit 状态在模拟缓存小 4.6-5.0× 下保持 96-101% 增益，误差反馈无可测增益；等成本下 4-bit 全 token 保 98-100%，而 1/4 token 16-bit 仅保 31-48%；Qwen3.5-4B 100 样本复核一致（视觉 KV 删除后阅读任务残留 ≤6%）。

## 研究背景与动机 (Background & Motivation)

- Qwen3.5 以三个 Gated DeltaNet 层 + 一个 gated softmax 注意力层重复堆叠，原生多模态：视觉特征从输入嵌入进入并与文本过同一栈。
- 视觉 token 剪枝与多模态 KV cache 压缩均假设"删除/压缩某视觉 token 的行即删除/压缩模型所知"。
- 混合架构中视觉信息可能驻留于循环状态与卷积缓存——服务引擎对 KV 格式化了，但循环状态仍全精度存储——回答决定剪枝与压缩的安全边界。

## 核心方法与创新点 (Methodology & Innovations)

1. **单次干预协议**: 最后一张图像 token 后仅改一种记忆，让问题与答案读取被改记忆（4.1 两阶段读取）。
2. **归一化测量**: 任务精度在"无图运行"与"未改动运行"间归一化（4.3），1 = 改动记忆仍提供全部图像增益。
3. **精度干预**: 4-bit KV + 6-bit 状态组合、误差反馈对照（6.2-6.4）。
4. **跨尺寸复核**: 0.8B 主实验 + 4B 100 样本验证。

## 实验设计与结果 (Experiments & Results)

- **介质定位**: 视觉 KV 行删除 → 阅读任务残留 ≤7%（POPE 53%）；循环状态删除 → 66-97%；卷积缓存仍通过。
- **低比特鲁棒**: 4-bit KV + 6-bit 状态在缓存小 4.6-5.0× 下保 96-101% 增益。
- **token vs 比特**: 等成本下 4-bit 全 token（98-100%）远优于 1/4 token 16-bit（31-48%）。
- **4B 复核**: 视觉 KV 删除残留 ≤6%；状态清零（保留卷积缓存）无损。

## 局限性与未来展望 (Limitations & Future Work)

- 阅读任务与 POPE 的介质依赖差异提示任务类型影响安全边界，更多任务族待测。
- 干预在"最后图像 token 后"单点进行，对话中多轮图像的介质归属未覆盖。
- 9B 尺寸仅结构描述，未实验。

## 学术启发 (Takeaways for My Research)

1. **混合架构的压缩必须显式建模循环状态**: 线性注意力层的视觉信息驻留于状态而非 KV——对 GDN/Mamba 类 VLM 的 KV 压缩方案（KIVI、QoQ 等）是必要补充分析。
2. **"等成本 token vs 比特"权衡**: 4-bit 全 token 优于 16-bit 1/4 token——位宽比 token 数更影响混合模型记忆保真，指导压缩预算分配。
3. 该干预协议（归一化增益 + 单次记忆改动）是低成本的压缩安全性评估工具，可复用于任何混合架构。
