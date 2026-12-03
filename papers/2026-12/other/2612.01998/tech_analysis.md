# GOCS: Gradient Backpropagation of One Chunk is All You Need for Streaming Video Generation

- **arXiv ID**：2612.01998
- **论文标题**：GOCS: Gradient Backpropagation of One Chunk is All You Need for Streaming Video Generation
- **作者**：Zhang、Yin、Wang 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 15:09:50 UTC，即北京时间 2026-12-01 23:09:50
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.01998

## 1. 核心速览

- **研究主题**：流式视频生成 on-policy 训练的激活内存压缩：全窗口轨迹构建与梯度计算分离，顺序 chunk 立即反传（GOCS），峰值生成器内存从 O(|G|M+C) 降到 O(M+C)
- **一句话总结**：常规多 chunk backward 为每个监督 chunk 保留独立计算图，峰值内存随 rollout 长度增长；GOCS 先 no-grad rollout 构建单一全窗口分布匹配目标，再按时间序 replay 轨迹并对每个监督 chunk 立即反传——在 stop-gradient chunk 间转移、精确 cache replay、梯度累积期间参数固定下，证明顺序 chunk backward 与同时全窗口 backward 的生成器梯度相同；<60GB/GPU 实现 Wan2.1-T2V-14B 480p on-policy 训练（首次），1.3B 与 14B 规模四步多分辨率生成 SOTA 流式性能

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：流式视频生成 on-policy 训练的激活内存压缩：全窗口轨迹构建与梯度计算分离，顺序 chunk 立即反传（GOCS），峰值生成器内存从 O(|G|M+C) 降到 O(M+C)。论文摘要要点如下：

> Autoregressive streaming video generation enables low-latency, long-horizon synthesis, but scaling on-policy training to foundation models is constrained by activation memory. Conventional multi-chunk backward retains a separate computation graph for every sup……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. no-grad rollout：完整轨迹记录（无梯度），构建单一全窗口分布匹配目标
2. 时间序 replay + 逐 chunk 立即反传：边 replay 边释放计算图，峰值内存与 chunk 数解耦
3. 等价条件：stop-gradient chunk 间转移、精确 cache replay、梯度累积期间参数固定——数学证明梯度相同
4. 不改变推理栈（inference stack 原样复用）

## 4. 实验设计与结果 (Experiments & Results)

- 峰值生成器内存 O(|G|M+C)→O(M+C)（|G| 为监督 chunk 数）
- <60GB/GPU 跑 Wan2.1-T2V-14B 480p on-policy 训练——此前内存不可行的训练变为实用配方（首次演示）
- 1.3B 与 14B 规模、四步多分辨率生成下 SOTA 流式性能
- 训练目标保持不变（与全窗口分布匹配一致）

## 5. 局限性与未来展望 (Limitations & Future Work)

- replay 增加计算时间（内存-时间权衡）
- stop-gradient chunk 间转移的近似影响未量化
- 仅视频扩散流式生成，其他自回归任务未验证
- 分布匹配目标依赖教师质量

## 6. 学术启发 (Takeaways for My Research)

1. 内存-计算权衡：用 replay 时间换峰值内存，14B 480p on-policy 首次可行（<60GB）
2. 顺序 chunk backward 与全窗口等价的三个条件（stop-gradient+精确 replay+固定参数）是可复用的训练设计准则
3. 全窗口分布匹配不需要同时保留所有监督 chunk 的计算图——训练内存结构性优化
