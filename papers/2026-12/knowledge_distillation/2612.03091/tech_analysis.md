# Distilling Model-Inherent Reasoning Circuit for Large Language Models (RCD)

## 核心速览

- **研究主题**：电路级知识蒸馏——用 Transformer 边构成的关键电路（reasoning circuit）刻画模型内在的推理模式，并蒸馏其"预测效应"而非表示本身。
- **一句话总结**：RCD 先用 EAP-IG（Edge Attribution Patching + Integrated Gradients）为教师与学生各自发现模型固有的推理电路（每模型一个，区别于 Circuit Distillation 的功能对齐），再把电路中每条边激活缩放 1−ρ、对齐两模型在选定 token 上由此诱导的 logit 变化 Δ；数学推理（MetaMathQA 50K，Qwen2.5-Math-7B→1.5B）上 ABKD+RCD 平均 pass@1 77.26%（最佳单任务 84.99%），代码生成（WizardCoder）上 Qwen2.5-Coder-7B→1.5B 的 Naive KD+RCD 平均 60.84%（超 Naive KD 1.42 点、超 Causal Distillation 0.31 点），DeepSeek-Coder-6.7B→1.3B 的 ABKD+RCD 47.11%（超 ABKD 1.4 点）；理论证明了真实电路恢复保证与 RCD 经验损失对教师/学生真实电路预测效应总体差异的控制。

## 研究背景与动机 (Background & Motivation)

KD 广泛用于 LLM 压缩，但输出分布对齐不能显式刻画教师推理能力的内部计算；直接对齐功能对应的注意力头/MLP 块表示（如 Circuit Distillation）又有风险：不同架构/容量的模型在预训练中学到的电路级推理模式本就不同（图示 Qwen2.5-Coder 系列 1.5B 在中间层调用更多注意力头提取输入、7B 前向模式更简单）——强行对齐表示会破坏学生的内在推理模式。需要既利用电路洞察又不破坏学生固有模式的蒸馏方法。

## 核心方法与创新点 (Methodology & Innovations)

1. **忠实电路发现**：EAP 计算每条边的归因分数，但逐边干预需数百万次前向，采用 Integrated Gradients 近似（EAP-IG）高效归因；每个模型发现各自的电路 Ĉ_M。
2. **效应蒸馏而非表示蒸馏**：对响应位置 t，把电路 C 中所有边传递的激活缩放 1−ρ（ρ∈[0,1] 衰减系数），定义电路效应 Δ_{M,t}=z(∅)−z(Ĉ_M)（无电路 vs 有电路的 logit 差）；RCD 匹配教师与学生的 Δ——对齐"电路被削弱后预测怎么变"，而非边或表示本身。
3. **理论保证**：(i) EAP-IG 恢复真实电路的条件；(ii) 真实电路间预测效应差异的总体界由经验 RCD 损失控制。
4. **与任意 base KD 损失组合**：Naive KD 与 ABKD 上即插即用。
5. **跨架构分析**（附录 A）：不同模型电路的定性/定量比较与基于表示的归一化。

## 实验设计与结果 (Experiments & Results)

- **设置**：数学推理 MetaMathQA 50K，教师 Qwen2-Math-7B/Qwen2.5-Math-7B-Instruct，学生 1.5B 对应；代码生成 WizardCoder（Evol-Instruct），教师 Qwen2.5-Coder-7B/DeepSeek-Coder-6.7B，学生 1.5B/1.3B；3 次独立试验均值±标准差。
- **关键数字**：
  - 数学（Qwen2.5-Math-7B→1.5B，ABKD+RCD）：78.51/54.14/66.32/84.99/69.52，平均 77.26；最强基线 AMiD 平均 75.43（+1.83 点）。
  - 代码（Qwen2.5-Coder-7B→1.5B，Naive KD+RCD）：HumanEval 56.71、MBPP+ 63.10、平均 60.84（Naive KD 59.42、Causal Distillation 60.53、Circuit Distillation 仅 45.88——功能对齐式电路蒸馏在此失效）。
  - 代码（DeepSeek-Coder-6.7B→1.3B，ABKD+RCD）：平均 47.11（ABKD 45.71、SFT 47.54 被微超）。
  - 注意 RCD 增益幅度温和（1–2 点）， Circuit Distillation 的大幅掉点（45.88 vs 59.42）反衬"对齐效应而非表示"的必要性。
- **附加消融**：理论结果验证、参数敏感性（ρ 与衰减 token 选择）、电路保持度（RCD 训练后学生电路是否被扰动）、与学生生成输出（SGO）方法对比、运行时分析。

## 局限性与未来展望 (Limitations & Future Work)

- 增益温和（多数配置 +1–2 点）且依赖 base KD（ABKD 组合时才有最佳数字，Naive KD+RCD 在 DeepSeek 上 44.53 反而低于 ABKD 基线 45.71）。
- 电路发现是任务特定的（每任务一个电路），跨任务泛化与电路稳定性依赖校准数据；EAP-IG 归因仍要大量前向（虽比逐边干预便宜）。
- 只测 7B→1.5B 同家族代码/数学蒸馏，跨家族/更大规模（如 32B→7B）与通用对话任务未验证。
- ρ 等超参数敏感（附录 E）；电路忠实度的上限受 EAP-IG 近似质量约束。

## 学术启发 (Takeaways for My Research)

1. **"对齐效应而非表示"是机制蒸馏的正确抽象**：预测效应对电路扰动的响应函数 Δ(ρ) 是低维、可比的接口——与 2612.03270 函数空间敏感度（M=I 几何）呼应：都是把"内部怎么算"转化为"输出怎么变"的一阶对象。
2. **预训练固有模式不可强扭**：Circuit Distillation 掉点与 RCD 成功的对照是明确证据——蒸馏目标应尊重学生的先验结构（与 2612.02892 on-policy 缓解风格差、2612.03585 的"等价性多层"议题同源）。
3. **电路发现的工程化**：EAP-IG 把归因成本从 O(边数×前向) 降下来，使电路级蒸馏在小团队可行；但任务特异性意味着"每任务一次发现"的成本要计入。
4. 复现切入点：小模型（Qwen3-0.6B 学生）+ GSM8K 子集 + EAP-IG（TransformerLens 实现）即可复现"ρ 扫描下 Δ 对齐损失"的核心训练循环。
