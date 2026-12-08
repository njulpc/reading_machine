# CoSR: Memory-Efficient FP8 Training for Multitask Reinforcement Learning

- **arXiv ID**: 2612.10972
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.LG（FP8 训练 / 强化学习系统）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: FP8 常驻（FP8-resident）在线 actor-critic 强化学习训练，解决确定性写回抑制小于量化步长的更新问题。
- **一句话总结**: CoSR 发现 FP8 在线 actor-critic 中确定性写回会抑制小于量化步的更新而损害长期性能，提出双向最优舍入耦合（CoSR）；在 DeepMind Control Suite、Meta-World 等基准上以 FP8 存储参数与主要优化器状态，训练状态内存大降的同时性能媲美高精度基线，并支持联合训练 165 个任务。

## 研究背景与动机 (Background & Motivation)

- 低精度训练通过降低数值表示与算术位宽来降低计算、数据搬运与存储成本；FP8（Micikevicius et al., 2022）已在大规模深度学习证明可提升吞吐、降低显存（Peng et al., 2023; Xi et al., 2025）。
- 本文用 FP8 存储参数与迭代间主要优化器状态，减少对持久高精度副本的依赖。
- 但保期望（stochastic rounding 类方法）不控制舍入误差如何组合（Suresh et al., 2022）；实测（图 1b）随机舍入 SR 的前向/反向 RMS 舍入噪声超过 1×——噪声大于更新信号，长期训练退化。

## 核心方法与创新点 (Methodology & Innovations)

1. **问题刻画**: 确定性写回会抑制幅度小于 FP8 局部间隔（gap）的更新（图 1b 蓝点双轴超 1×），小更新长期累积损失造成性能退化。
2. **CoSR（Coupled Stochastic Rounding，双向最优舍入耦合）**: 极值耦合引理（extremal-coupling lemma）基础上的双向最优权重耦合（Proposition 1）；RTN 把一半亚间隔更新舍回、另一半进整格，而 SR 与 CoSR 保持 R≈1（更新与舍入的耦合比）。
3. **紧凑统计、无稠密补偿缓冲**: 以紧凑统计量维持主训练状态 FP8 常驻，不引入稠密高精度补偿 buffer，降低内存与计算。
4. **系统收益**: 内存降低使联合训练 165 个任务成为可能（容量扩展实验 D.4）。

## 实验设计与结果 (Experiments & Results)

- **基准**: Meta-World-50、DeepMind Control Suite、HumanoidBench-Medium、ShadowHand 等，附录 B 详列基线与精度配置（B.7）。
- **核心结果**: CoSR 性能媲美高精度基线，同时训练状态内存显著降低；跨算法扩展性（D.5）。
- **机制证据**: 图 1(b) 中 SR 点双轴超 1×（噪声>信号），CoSR 抑制该现象；R≈1 保持更新-舍入耦合。
- **内存/延迟**: 附录 D.3 报告内存与更新延迟；D.4 给出固定内存预算下的容量扩展曲线。

## 局限性与未来展望 (Limitations & Future Work)

- 评估限于 actor-critic 类 RL 与所列基准，向更大规模 RLHF/PPO 训练外推需验证。
- FP8 格式细节（E4M3/E5M2 分配）与超参敏感性依赖附录配置，泛化性未充分讨论。
- 极值耦合的理论分析基于局部 gap 假设，极端分布偏移下界可能松动。

## 学术启发 (Takeaways for My Research)

1. **"写回抑制"是低精度训练的新失效模式**: 不同于前向/反向舍入噪声，写回路径的确定性截断会系统性抹除小更新——评估低比特训练方法时应单独审计写回路径（writeback path）。
2. **耦合设计思想可迁移**: 双向最优耦合（extremal coupling）把"舍入误差组合"从期望保持升级为联合分布保持，对低比特优化器状态（momentum/second moment）量化有直接借鉴。
3. "紧凑统计替代稠密补偿缓冲"对端侧持续学习/RL 微调的系统设计有参考价值：小模型 FP8 常驻 + 紧凑统计或可在单卡上联合训练多任务。
