# TanPPO: 4-Bit Reinforcement Learning for Diffusion Models

- **arXiv ID**: 2612.20643
- **提交日期**: 2026-12-13（v1，abs 页 Submission history，2026-12-13 18:57）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-16
- **分析级别**: 精读（quantization）
- **证据边界**: 本分析基于 arXiv 摘要与 abs 页信息撰写，未逐句核对全文；所引数字均来自摘要。

## 核心速览

- **研究主题**: 4-bit 扩散模型的强化学习后训练（量化感知 RL）。
- **一句话总结**: 作者揭示普通 PPO 在 4-bit 扩散模型上失败的两个机制——激活取整把小的 adapter 更新变成不连续的预测跳变、高斯策略把梯度权重压到直通梯度与高精度最不一致的后期去噪步——提出切线策略优化（TanPPO）：在连续 adapter 空间做一阶 score 投影度量更新、同前向正则化 adapter 输出、把日程权重移向前段去噪；Qwen-Image-2.1-Turbo 物理 NVFP4 kernel 上 TanPPO 获 PickScore +0.64（BF16 评估）/+0.76（FP4 评估），rollout 提速 2.55×、训练轮 1.88×、推理 2.05×，而加权 FP4 PPO 仅 +0.05 甚至停滞。

## 研究背景与动机 (Background & Motivation)

- 4-bit 推理让扩散模型更便宜，但当 rollout 与训练前向都使用 4-bit 权重/激活时，普通策略优化会失败或停滞——这阻碍了"量化模型 + RL 后训练"的组合落地。
- 失败机制一：激活取整（activation rounding）使得微小 adapter 更新在预测上产生不连续的跳变，奖励面变得崎岖。
- 失败机制二：扩散策略的高斯形式把梯度权重集中到后期去噪步，而恰好在这些步上直通（straight-through）梯度与高精度梯度最不一致。

## 核心方法与创新点 (Methodology & Innovations)

1. **切线 score 投影**: 在连续 adapter 空间用一阶 score 投影来度量策略更新，绕开取整带来的不连续——估计量建立在切空间而非离散权重空间。
2. **同前向输出正则化**: 在同一前向传播中正则化 adapter 输出，抑制量化前向下的预测漂移。
3. **日程重加权**: 将优化权重从后期去噪步移向前段步，匹配"直通梯度可靠性"随去噪进程的分布。
4. **物理 4-bit 训练通路**: 在真实 NVFP4 kernel + 合并 adapter 上运行（非模拟），并兼容 SVDQuant 评估。

## 实验设计与结果 (Experiments & Results)

- 主实验：7B Qwen-Image-2.1-Turbo，物理 NVFP4 kernel；TanPPO 在 BF16 评估下 PickScore +0.64、原生 FP4 评估下 +0.76；对比加权 FP4 PPO 仅 +0.05（停滞）。加速：rollout 2.55×、完整训练轮 1.88×、推理 2.05×（相对折叠 BF16）。
- 对照评估：匹配 SVDQuant 的 Qwen 上 TanPPO +0.74 超过 BF16 参照的 +0.63。
- 受控消融（SD3.5-Medium，PickScore/文本识别/JPEG 可压缩性）：分离切线估计器与日程加权，TanPPO 恢复 BF16 PickScore 增益的 96%，而加权 FP4 PPO 反而丢 2.26 点。
- 视频扩展：Wan2.2-TI2V-5B 上原生 NVFP4 TanPPO 提升美学分，rollout 1.48×、训练轮 1.32× 加速，而匹配 FP4 PPO 使模型退化。

## 局限性与未来展望 (Limitations & Future Work)

- 方法针对扩散模型的去噪日程与高斯策略结构，向自回归 LLM 的 RL（PPO/GRPO 类）迁移需要重新推导"不可靠梯度区域"的分布。
- 依赖真实 FP4 kernel 做训练通路，模拟环境下结论可能不同；摘要未讨论 8-bit 等较宽格式的行为。
- 只报告奖励模型（PickScore/美学分）指标，生成质量的人评与多样性未覆盖。
- 未来方向：切线估计向其他量化格式（INT4/FP8）与 LLM 推理 RL 扩展；与 QAT 结合。

## 学术启发 (Takeaways for My Research)

1. **"梯度可靠性分布"是量化训练的核心变量**：本文把"哪一步的直通梯度不可信"从隐性问题变成可测量、可重加权的对象，这套分析框架可移植到任何 STE 量化训练。
2. 量化感知 RL 是少有人做的组合赛道：多数量化论文止步于 PTQ/QAT，"先量化、后 RL"的失败模式与修复方法本身就是贡献点。
3. 消融设计（固定格式/日程变量、恢复 BF16 增益百分比）值得借鉴为我们的评测范式。
4. 证据边界：分析基于摘要，切线投影的数学构造与训练超参以全文为准。
