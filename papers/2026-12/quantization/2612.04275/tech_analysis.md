# Who Should Share a Scale? Correction-Aware Token Regrouping for Multimodal KV Cache Quantization (CATR)

## 核心速览

- **研究主题**：多模态大模型（VLM）2-bit KV cache 量化中"哪些 token 应该共享同一个量化尺度"的 block 成员优化问题。
- **一句话总结**：论文发现 key 重建误差更低的 token 分组不一定带来更低的注意力输出误差（因为 Jensen bias 校正与分组耦合），提出 CATR——用 prefill 查询引导固定容量 block 间的有界 token 交换、以"校正后注意力层输出误差"一阶代理为目标重排 token，在三个 VLM 上以更低有效位宽（3.31 bits，省 14.0–24.9%）达到相当或更高的平均精度。

## 研究背景与动机 (Background & Motivation)

VLM 推理中视觉+文本 token 序列很长，KV cache 是显存主导开销，2-bit 量化成为刚需。Block-wise per-channel key 量化（KIVI 等）让同一 block（如 64 token）内所有 token 共享逐通道 scale：单个幅值异常的 token 会撑大步长、拖垮同 block 其他 token 的重建精度。已有改进（DKVQ 自适应粒度、SKVQ 通道重排、OScaR 旋转+token scaling、AKVQ-VL 按显著性分配精度、窗口/模态感知分组）都只改量化统计量或粒度，**block 成员仍由到达顺序决定**。作者的关键观察：注意力 logit 量化后会因 Jensen 不等式产生权重膨胀，需要 Jensen bias 校正（β = (1/24d)·Σ[Rq]_c²·Δ̃²，该校正在 block 内对给定 query 是常数），因此"key 重建误差小"的分组在校正后未必输出误差小——分组同时改变了重建误差和校正量。Fig.1 显示到达序 block 在 Jensen 校正后仍有明显输出误差尖峰。

## 核心方法与创新点 (Methodology & Innovations)

1. **校正感知优化目标**：以量化+Jensen 校正后的注意力层输出误差（经 W_O 投影的归一化失真，式(6)，能量下限 ε=10⁻¹²）为分组准则，而非 key 重建误差；捕捉重建与校正的联合效应。
2. **视觉/文本分流池**：两模态 token 分别进入独立 block 池（模态不共享尺度，容量固定 G=64），未填满 block 保留 BF16。
3. **一阶敏感度打分**：对候选放置计算 ΔL 的一阶估计（式(7)），敏感度 g 通过 W_O 与 softmax 竞争项（值向量中心化 v−o）回传；风险分 r_i 对 query/head 取绝对值求和防止抵消。
4. **有界交换搜索**：每窗口 M=4 个 block、每块预留 m=4 个候选槽（其余 60 个 anchor 不动），候选取自当前块风险分 top-m；计算"校正感知代价" c_{i→b}（同时计入移动 token 与目标块 anchor 的重建+校正变化），解 16×4 容量约束指派问题（式(12)）。
5. **零训练零校准**：仅用 prefill 的最后 n=min(16,N) 个 query（8 拟合 + 4+4 诊断），不改变 token 数、block 容量、2-bit 编码与 KV 存储预算；新来的 token 按到达序在 buffer 满 64 时直接量化，不重跑 CATR。

## 实验设计与结果 (Experiments & Results)

- **设置**：Qwen3-VL-2B/4B-Instruct、InternVL3.5-4B；OCRBench、DocVQA（ANLS）、AI2D、ScienceQA、MMStar 五个基准；对比 KIVI、DKVQ、OScaR、AKVQ-VL 与 BF16，分"各方法原生配置（比有效位宽）"和"统一 2-bit 对齐"两种设定。
- **关键数字**：
  - Qwen3-VL-2B 原生配置：平均精度 77.64%，比 DKVQ 高 0.94%；有效 KV 位宽 3.31 bits，比 AKVQ-VL（3.88 bits）省 14.7% 存储；相对 BF16 仅掉 1.54% 精度、省 79.3% KV 存储；5 个基准中 4 个最佳。
  - 统一 2-bit：Qwen3-VL-2B 平均 77.75%，比最强基线 KIVI 高 1.96%，落后 BF16 仅 1.43%；三个模型上平均精度全部第一。
  - 消融（重排策略对比，校正后输出 NMSE↓/分数↑）：Arrival 0.2736/71.66、54.30；Random 0.2739/72.05、54.27；K-MSE 0.2738/72.09、54.49；CATR 0.2730/72.18、55.08——校正感知目标全面优于按 key 误差指派。
- 摘要级结论：在三个模型上以 14.0–24.9% 更少的有效比特达到相当或更高平均精度。

## 局限性与未来展望 (Limitations & Future Work)

- 评测集中在 2-bit（误差最大、分组最敏感的场景）；方法本身不依赖位宽，但更高位宽/混合精度下的收益未验证。
- 每窗口需一次搜索（解小规模指派问题），prefill 开销与实时性影响未量化报告；多轮对话中历史 block 不重排，长期会话的累积误差未知。
- 敏感度用一阶近似+少量拟合 query（8 个），对分布外提示的鲁棒性未讨论。

## 学术启发 (Takeaways for My Research)

1. **"校正后误差"应成为 KV 量化的统一优化目标**：重建误差只是代理目标，凡是有后处理（RoPE、bias 校正、旋转）的量化链路都应把后处理纳入目标函数——这与 AWQ 的"激活感知"思想同源但指向注意力输出端。
2. **组合优化视角的 KV 布局**：把 token→block 指派写成容量约束指派问题（指派矩阵式(12)）是干净的形式化，可迁移到混合精度分配、稀疏注意力保留集选择。
3. **敏感度回传技巧**：g 经由 W_O 与 softmax 中心化值回传（式(8)）是即插即用的"哪些 token 重要"评分器，可与 2612.03029 的"预测偏差诊断"互补：一个管布局、一个管表示。
4. 复现门槛低（无需训练/校准），适合在 Qwen3-0.6B 上用合成 query 验证"校正感知重排降低输出 NMSE"的核心claim；注意 VLM 依赖不在 0.6B 文本模型上，需以纯文本 KV 简化复现。
