# StreamViT-Prune (SVP): Causal Token Reduction Inside Vision Transformers for Efficient Streaming Video-LLMs

## 核心速览
- **研究主题**：流式视频大模型的 ViT 内部因果 token 剪枝——把 token 缩减从"LLM 之前"前移到"ViT 编码器内部"，且严格因果（只用当前帧及历史帧信息）。
- **一句话总结**：免训练框架 SVP 在 ViT 选定的若干层渐进式剪除低分 token（注意力重要性 × 时间新颖性双信号 + EMA 平滑），在 10% 预算下于 LLaVA-OneVision-7B 上减少 23.5% 视觉 GFLOPs、18.4% ViT 编码延迟，且预算越紧优势越大（对最强基线的流式平均优势从 30% 预算的 0.2 分增至 10% 预算的 1.8 分）。

## 研究背景与动机 (Background & Motivation)
- 流式 Video-LLM 每帧都过完整 ViT，视觉编码是在线推理瓶颈。
- 现有降本手段各有缺陷：STC 类特征复用对"已变化区域复用过期特征"不敏感（Figure 1 的反例）；ToMe/VisionZip 类在 ViT 内部合并或 LLM 前选择，但要么破坏空间结构要么没省 ViT 计算。
- 关键观察：token 重要性应在 ViT 的多个层级上**渐进地、因果地**估计——当前帧内重要性（注意力接收量）与相对历史帧的新颖性互补。

## 核心方法与创新点 (Methodology & Innovations)
1. **渐进式层内剪枝**：在 R 个选定层按递减预算 N_0 > N_1 > … > N_R = N_cand 缩减活跃序列，剪枝后剩余 token 参与后续层的注意力与 MLP，直接降低二次方注意力与线性 MLP 成本；候选池 N_cand = γ·N_llm（γ≥1）。
2. **双信号打分**：(a) 注意力重要性 a_i = 跨头跨 token 的注意力接收总量（式 4）；(b) 时间新颖性——先算各头注意力分布 p_h 与头均值 p̄ 的余弦一致度 g(ℓ) 作为帧内稳定性，再结合与历史比较帧的差异打分；二者融合最优（比单信号在五基准平均上高 1.4/1.8 分）。
3. **跨层 EMA 平滑**：对跨剪枝层存活的 token 分数做指数滑动平均 s̄ ← ηs + (1−η)s̄，抑制单层估计不稳。
4. **严格因果**：第 t 帧只能用 ≤t 帧的信息，满足流式约束；对 Qwen3-VL 的 2×2 merger 情形，把每个 merger 组当作剪枝单元、用组员均值特征打分。
5. **免训练、零架构修改**：直接作用于现成 ViT 权重。

## 实验设计与结果 (Experiments & Results)
- **设置**：LLaVA-OneVision-7B 与 Qwen3-VL-8B-Instruct；每帧 196 视觉 token；0.5 FPS 增量输入协议；基准含 StreamingBench、OVO-Bench、EgoSchema、MLVU、Video-MME；保留率 30%/20%/10%（对进入 LLM 的 196 token 定义）。
- **精度**（Table 1/2）：三个保留率下 SVP 的 Streaming Avg. 与 Offline Avg. 均为压缩方法中最优，30%/20% 保留率下 Offline Avg. 甚至超过未压缩参考；对最强基线的 Streaming 平均优势：30% 时 +0.2，10% 时 +1.8。
- **效率**（Table 3，10% 预算，每 4 帧 chunk）：视觉 GFLOPs 982.1（ReKV 基线 1283.6，−23.5%），ViT 编码+打分选择延迟 28.0ms（ReKV 34.3ms，−18.4%），解码吞吐 43.3 tok/s 为全部方法最高；STC 虽原始 GFLOPs 更低但编码更慢且 Streaming Avg. 低 4.0 分。
- **消融**：仅注意力 59.3 / 仅新颖性 58.9 / 融合 60.7（五基准平均）；对起始层、层间隔、比较帧数、γ 做敏感性分析（Figure 4）。

## 局限性与未来展望 (Limitations & Future Work)
- 剪枝位置与预算曲线需人工设定层集合与 γ，未做到完全自适应。
- 在 merger 结构（Qwen3-VL）上以组为单元，粒度受限于 2×2 patch 组。
- 只评估到 8B 级模型；对更长的记忆（跨 chunk 的 token 存活）未做显式建模。

## 学术启发 (Takeaways for My Research)
1. **"何时剪"比"怎么剪"更影响成本**：把剪枝前移到 ViT 内部多层渐进执行，同等预算下比 LLM 前一次性选择多省了编码器 FLOPs——对 Qwen3-0.6B 级多模态小模型的视觉端压缩有直接借鉴意义。
2. 双信号（帧内注意力 × 帧间新颖性）+ EMA 是免训练剪枝的低成本标配组合，实现简单、消融证据充分，可作为任何 token 剪枝实现的默认起点。
3. 论文给出"精度-编码延迟"联合报告范式（Table 3 同时报 GFLOPs/延迟/吞吐/精度），复现与对比时应沿用，避免只看压缩率。
