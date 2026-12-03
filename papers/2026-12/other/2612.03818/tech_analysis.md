# Re2Re: 用"重建保语义"奖励做强化学习式视觉 token 压缩

- **arXiv ID**: 2612.03818
- **标题**: Reconstruct to Retain: Reinforced Visual Token Compression via Semantics-Preserving Rewards
- **v1 提交日期**: 2026-12-02（cs.CV）
- **机构**: KlingAI Research（清华实习生工作）
- **代码**: 文中未给出公开代码链接

---

## 1. 核心速览

**研究主题**：长视频理解的视觉 token 压缩——用重建误差作奖励、RL 训练 token 选择器。

**一句话总结**：Re2Re 先训练一个掩码特征重建模型（MAE 式），冻结后把"被丢弃 token 的重建误差"转化为标量奖励，用 group-relative RL 训练一个 1.71M 参数的 query-agnostic 选择器，在 Qwen3.5-9B 上 40% 保留率时平均分 **67.70 反超未压缩 Vanilla 67.57**，端到端加速 **4.32×**、压缩开销仅 87 ms，且 0.8B 上训练的选择器可零样本迁移到 35B-A3B。

---

## 2. 研究背景与动机 (Background & Motivation)

长视频 MLLM 推理成本高，根源是视觉 token 冗余。现有压缩启发式有三类：特征相似度、注意力权重、线性/子空间近似，但有两个硬约束：

1. **架构依赖**：注意力分数等信号在无 CLS 视觉编码器或 linear-full 混合注意力的新 MLLM（如 Qwen3.5）上拿不到；
2. **代理性**：启发式分数只是重要性的间接代理，缺乏"剪枝后保留子集在多大程度上保住了原视觉表示"的显式、任务无关度量。

核心问题：**能否学到与架构无关的视觉 token 选择器，直接优化剪枝后的信息保留？**

Re2Re 的洞见：给定保留子集，用预训练重建模块从保留 token 预测被丢弃 token 的特征——**重建误差越低，说明保留子集对丢弃部分的信息保真度越高**。该信号纯来自视觉特征空间，与架构信号、文本 query 全部解耦；且它是"剪枝后表示质量"的直接定量度量。

---

## 3. 核心方法与创新点 (Methodology & Innovations)

1. **形式化**：视频经冻结视觉编码器得 $X\in\mathbb{R}^{T\times N\times d}$；保留预算集 $\mathcal B=\{\rho_1<\cdots<\rho_m\}$，要求嵌套子集 $\mathcal K_1\subseteq\cdots\subseteq\mathcal K_m$（大预算扩小预算的选择）。目标是最大化各预算下的质量函数 $\mathcal Q(\mathcal K_j;X)$。
2. **视觉重建奖励模型**（MAE/VideoMAE 启发的特征域重建）：
   - 固定特征归一化 $\tau$ 得 $Z=\tau(X)$，被剪 token 当掩码；
   - 训练重建器 $D_\phi$：$\mathcal L_{\text{rec}}=\mathbb E[\frac1{|\mathcal M|}\sum_{i\in\mathcal M}\ell(\hat z_i,z_i)]$，$\ell$ 为 Smooth L1（特征通道平均）；
   - 全序列失真 $\mathcal D_\phi(\mathcal K,\mathcal M)=\frac1{TN}\sum_{i\in\mathcal M}\ell(\hat z_i,z_i)$（保留 token 计零）；
   - 奖励用零预测基线归一化：$R_\phi=1-\frac{\mathcal D_\phi}{\max(\mathcal D_0(X),\epsilon)}$，$\mathcal D_0$ 为同视频所有候选子集共享，同视频内失真越低奖励越高。最终 $\mathcal Q(\mathcal K;X)=R_\phi(\mathcal K,\mathcal I\setminus\mathcal K)$。
3. **强化学习选择器**：
   - 策略为 Plackett–Luce 排序分布：按分数 softmax 逐位无放回采样，天然支持嵌套子集（同一排序切不同预算）；
   - group-relative RL：同一保留预算下比较 $G$ 组候选子集，优势 $\widetilde A_q^{(g)}$ 经 $\epsilon_A$ 防零分母处理后做 policy gradient：$\mathcal L_{\text{sel}}=-\frac1{mG}\sum_{g,j}\widetilde A_j^{(g)}\ell_j^{(g)}$。
4. **推理即弃重建**：推理时只留选择器一次前向打分，选出的**原始特征**直接喂 LLM，零重建成本；全程自监督，无需任务数据或标注。
5. **规模与训练成本**：重建模型 10.51M 参数（训练 16 卡 12 小时），选择器仅 1.71M（8 卡 2.5 小时）；重建训练用 Kinetics-400 + LLaVA-Video-178K，选择器训练用 LLaVA-Video-178K 纯视频内容。

---

## 4. 实验设计与结果 (Experiments & Results)

**设置**：主实验在混合注意力 Qwen3.5 家族（9B 主表 + 0.8B 轻量表），并测 Qwen2.5-VL 验证兼容性；基准 LVBench、Video-MME（无字幕）、LongVideoBench、MMVU、MLVU。对比 5 个 query-agnostic（VidCom²、VisionZip、UniComp、FastVID、SToP）+ 3 个 query-aware（HoliTom、EarlyTom、DyCoke）方法。

**主结果（Qwen3.5-9B，表 1）**：
- **40% 保留**：平均 **67.70 > Vanilla 67.57**（保留率 100.20%）；LVBench 49.45（+2.00 超次优）；
- **25% 保留**：平均 66.77，保留 98.83% 全模型性能；LVBench 48.55 仍超未压缩 48.03；
- **10% 保留**（激进 90% 剪枝）：平均 64.89，保留 96.05%，五个基准全部第一，超次优 UniComp **+1.33**；
- 对比之下 FastVID 在 10% 预算于 LVBench / LongVideoBench 分别落后 Vanilla 9.81 / 10.47 点；SToP 在 VideoMME-Medium 从 71.33 跌到 59.33；VidCom² 在 MLVU 从 77.64 跌到 67.57—— Re2Re 是唯一在所有预算所有基准都稳的方法。
- Qwen3.5 上 HoliTom/DyCoke 只能在 full-attention 层做操作，混合架构下明显变弱，印证架构无关设计的必要性。

**效率**：端到端 **4.32× 加速**，选择器开销仅 **87 ms**（附录 E 有延迟分解与跨预算效率分析）。

**零样本跨尺度迁移（4.4）**：0.8B 上训练的选择器直接用于 **Qwen3.5-35B-A3B** 无需重训，即插即用。

**消融（表 4）**：多分支结构、掩码策略、重建奖励三者各自贡献明显（附录 C 还对比了"学习式重建 vs 启发式近似""caption 奖励等替代奖励信号"，重建奖励的排序与判别力最佳）。

---

## 5. 局限性与未来展望 (Limitations & Future Work)

1. 重建奖励衡量的是**视觉特征保真**而非端到端任务指标，"重建好≠任务好"的边界情形可能存在（附录 C/H 讨论）；
2. 训练仍需 16 卡重建 + 8 卡选择器的两阶段预算，虽推理侧零成本，但小团队复现门槛不低；
3. 跨模型家族（Qwen → 其他家族视觉编码器）的迁移只验证到 Qwen2.5-VL，跨家族视觉空间差异大时奖励模型需重训；
4. query-agnostic 是双刃剑：对强文本条件检索类任务，query-aware 信号仍有互补空间。

展望：重建奖励可推广到其他压缩决策（帧采样、空间池化）；嵌套子集 + Plackett–Luce 的"一次排序多预算复用"机制可移植到 KV 压缩等场景。

---

## 6. 学术启发 (Takeaways for My Research)

1. **"重建误差即奖励"是压缩问题里的通用奖励工程模板**：把"剪枝/压缩后能否重建被丢弃信息"直接当 RL 奖励，免任务标注、免启发式调参，对 token 剪枝、KV 压缩、帧采样都适用。
2. **嵌套子集 + 排序分布**让多预算共享一个策略，一次训练全预算可用——压缩策略训练里值得标配。
3. **选择器极小化（1.71M）+ 训练重推理轻**的配比（重建器仅训练期存在）是干净的成本结构示范：重型监督信号留在训练期，部署面只留轻量件。
4. 跨尺度零样本迁移（0.8B→35B）提示**视觉冗余结构在同家族内是共享的**——压缩器泛化性研究应优先测家族内迁移。
