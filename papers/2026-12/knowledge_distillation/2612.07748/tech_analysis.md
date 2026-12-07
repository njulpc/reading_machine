# Distillation Without Completion: Decoupling On-Policy Distillation from Full Vocabularies and Full Rollouts (DWC)

- **arXiv ID**: 2612.07748
- **提交日期**: 2026-12-04（v1）
- **主分类**: cs.LG（OPD 的训练效率）
- **分析日期**: 2026-12-08

## 核心速览

- **研究主题**: on-policy 蒸馏的两条"继承自 RL"的不必要约束——每 token 全词表 KL、等整个 rollout 结束才更新。
- **一句话总结**: DWC 证明小样本候选集足以支撑教师监督（K-way 受限前向 KL 保持一致性）、因果教师反馈只依赖当前前缀（窗口化停止 + 前缀复用 + 同步边界终止），在 Qwen3-4B→1.7B 数学蒸馏上监督 token 吞吐 +29.1%（3,634 vs 2,814 obs/GPU-s）、完成时间 1.61× 更快（3.32h vs 5.36h），还把六基准宏观均分从 53.41% 提到 55.02%。

## 研究背景与动机 (Background & Motivation)

- 标准 OPD 每个 token 计算全词表 KL（输出头复杂度大），并继承 RL 的 episode 循环——rollout 全部完成才更新，慢token的长 rollout 拖累整个批次。
- 作者论证两条约束都不是 OPD 本质：少量采样候选就够教师监督（受限前向 KL 梯度一致性可证）；因果教师反馈只看当前前缀，与 rollout 是否完成无关。

## 核心方法与创新点 (Methodology & Innovations)

1. **K-way 受限监督**：学生在每个 token 只采样 K 个候选，教师只在这 K 个候选上给分布——附录证明受限前向 KL 的梯度目标一致性。
2. **窗口化停止（Windowed Stopping）**：rollout 不必跑完——前缀到当前窗口即可提供监督，长 rollout 不再阻塞批次。
3. **前缀复用与 KV-attention 面积分析**：已结束/退休的段（EOS 或随机停止）释放 KV，活跃 prompt 提供新鲜窗口 F_u 与复读前缀 R_u。
4. **同步边界终止（Sync θ）**：批次内所有 rollout 在同步墙处终止，剩余 rollout 截断回收，平衡 GPU 利用率。
5. **效率归因链**（A1→A5 消融）：K-way 监督降每观测成本（Full→A1）、同步边界终止消掉 actor 侧成本（A3→A4→A5）。

## 实验设计与结果 (Experiments & Results)

- **设置**：Qwen3-4B-Instruct-2507 → Qwen3-1.7B，12,800 条 DAPO-Math 提示，单张 H100。
- **数字**：监督吞吐 3,634 vs 2,814 obs/GPU-s（+29.1%）；数学推理蒸馏 3.32h vs 5.36h（1.61×）；六基准宏观均分 53.41% → 55.02%（效率提升同时质量也升）。

## 局限性与未来展望 (Limitations & Future Work)

- K 的选择与词表/任务相关，过小 K 在高熵 token 上可能失真（虽然理论上梯度一致）。
- 随机停止引入的截断偏差在超长推理任务（形式化证明）上未验证。
- 只测数学单域蒸馏；代码、agent 多轮场景的前缀复用结构不同。

## 学术启发 (Takeaways for My Research)

1. **质疑 pipeline 的"历史遗留约束"**：全词表 KL 与 episode 循环都来自 RL 传统，不是 OPD 的本质要求——审计自己 pipeline 里有多少"从来如此"的步骤，往往是最大的效率来源。
2. **效率与质量可以同升**：DWC 快 1.61× 的同时宏观均分 +1.6 点，说明"等 rollout 完成"本身就在引入训练偏差（慢样本主导批次组成）。
3. 输出头复杂度是 LLM 蒸馏的隐藏瓶颈（每 token 全词表 KL）——输出头剪枝/候选采样是与模型压缩天然正交的组合点。
