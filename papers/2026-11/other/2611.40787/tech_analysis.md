# 深度技术分析：MOSAIC-VLA: Merged Visual Tokens Need Their Weight Back

- **arXiv ID**：2611.40787
- **论文标题**：MOSAIC-VLA: Merged Visual Tokens Need Their Weight Back
- **作者**：Zhou, Jinghao, Tan, Qichen, Zhang, Xiaojie 等 9 人
- **领域分类**：other（KV cache/内存压缩等其他方向）
- **v1 提交时间**：2026-11-30 09:40:51 UTC，即北京时间 2026-11-30 17:40:51
- **证据范围**：arXiv 摘要页与官方 HTML 全文
- **原文链接**：https://arxiv.org/abs/2611.40787

## 1. 核心速览

- **研究主题**：VLA visual token merging 的注意力权重恢复。
- **一句话总结**：MOSAIC-VLA 识别合并 token 造成的 readout dilution，并用 log member count bias 与自适应空间划分恢复闭环控制成功率。

## 2. 研究背景与动机 (Background & Motivation)

大模型的显存与延迟瓶颈不仅来自权重，也来自 KV cache、注意力状态、token 序列和系统内存管理。围绕长上下文 KV cache 压缩、token/前缀复用、内存高效注意力与表示压缩等方向的研究，目标是在不改动权重的前提下降低推理时的内存与计算开销，其难点在于压缩信号的选择与误差在长序列上的累积控制。

本文聚焦的具体问题是：VLA visual token merging 的注意力权重恢复。论文在摘要中给出的动机原文为：「Visual token merging accelerates vision-language-action (VLA) policies but can reduce the attention allocated to retained visual information. A representative of multiple patches contributes only one attention key, reducing the region's attention weight relative to unchanged nonvisual tokens. We identify this effect as readout dilution and isolate its impact on closed-loop control in $\pi_{0.5}$ and OpenVLA-OFT. …」（arXiv 摘要原文）。围绕这一问题，本文的方法设计与实验论证见第 3、4 节。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 分析合并后每个区域只剩一个 attention key 造成的注意力稀释
2. 用 query-independent count deficit 与 representation-dependent residual 分解影响
3. 在全部 visual readout path 加入参数-free log count bias
4. 结合 adaptive spatial partition 降低 merging distortion
5. 训练-free 应用于 π0.5 与 OpenVLA-OFT

## 4. 实验设计与结果 (Experiments & Results)

- 减少 visual attention 约使 LIBERO 成功率减半；16 tokens/camera 下 count bias 使 π0.5 从 12.0% 升至 67.5%
- 75% visual tokens 减少时，平均 LIBERO 成功率与未压缩 policy 差距小于 0.8 个百分点，请求级加速 1.7–1.8×
- 真实机器人两项任务中 uniform merging 成功 1 次，count correction 为 30 次，完整方法为 85 次，未压缩为 81 次

## 5. 局限性与未来展望 (Limitations & Future Work)

- log count bias 是启发式校正，可能与特殊注意力模式冲突
- 只验证 VLA 控制场景
- 合并表示本身未学习，极端遮挡时仍可能丢失信息

## 6. 学术启发 (Takeaways for My Research)

- token merging 不仅改变表示，也改变注意力质量分配
- 成员数量本身应进入 attention logit
- 闭环机器人任务能揭示离线视觉指标看不到的压缩误差
