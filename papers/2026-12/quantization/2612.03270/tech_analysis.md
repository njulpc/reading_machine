# Where Compression Hurts: Function-Space Sensitivity for Mixed-Precision Neural Network Quantization

## 核心速览

- **研究主题**：混合精度 PTQ 的层-精度分配问题——用什么代理指标预测"某个具体量化动作对网络输出的真实损伤"。
- **一句话总结**：把具体量化扰动 ΔW 经 logit Jacobian 传播到输出端、以欧氏输出几何（M=I）度量一阶函数位移 S_F = Δwᵀ·E[JᵀJ]·Δw，在 ResNet-18/MobileNetV3-Small/DeiT-Tiny 上对实现损伤的排序预测达 ρ≈0.94–0.99；同时系统刻画了该一阶近似的适用边界（INT4 高保真、INT3 可用、INT2 失效）。

## 研究背景与动机 (Background & Motivation)

混合精度量化把位宽分配变成组合优化：L 个张量 × 3 种候选精度，ResNet-18 约 10¹⁰ 种、MobileNetV3-Small 约 10²⁵ 种分配，穷举不可行，因此分配质量取决于"压缩损伤代理指标"的好坏。现有代理各基于不同几何：参数位移 ‖Δw‖²（各向同性）、Hessian/GGN 损失敏感度（依赖任务损失曲率）、输出失真直接度量。作者指出三个常被混淆的概念——参数位移、任务损失位移、函数位移——可用统一形式 S_M(Δw)=ΔwᵀJᵀMJΔw 表达，问题归结为输出端度量 M 的选择，以及保留向量值切向响应 g=J·vec(ΔW)（而非立即压成标量）带来的额外信息。

## 核心方法与创新点 (Methodology & Innovations)

1. **函数空间敏感度（M=I）**：对每个层-动作对计算 g_{l,a}(x)=J_l(x)·vec(ΔW_{l,a})，S^F_{l,a}=E_x‖g‖²，即 E[JᵀJ] 的拉回度量；动作特定、固定校准集后与标签无关，且只需 JVP（Jacobian-向量积）无需显式构造 J。
2. **可加打分与切向干扰分析**：独立近似 S_ind=Σ_l S^F_{l,a_l}（每层-动作只profile一次，适合预算约束分配）；干扰项展开 S_int = S_ind + 2Σ_{l<k} g_lᵀg_k，显式刻画跨层一阶响应的增强/抵消。
3. **多个对照组分离混淆因素**：精确孤立非线性响应 d_{l,a}(x)=f_{θ+Δθ_l}−f_θ（保留输出方向但不线性化）、直接向量复合 S_direct-vec（层内非线性+层间线性）；与 S_weight、CE-GGN（H_f=diag(p)−ppᵀ）、参数-Hessian 对比。
4. **预算约束分配**：min Σ S^F_{l,a_l} s.t. Σ n_l·b(a_l) ≤ B·Σ n_l（参数加权平均精度约束），贪心/knapsack 求解。
5. **受控低位压力测试**：在 INT8 ResNet-18 上替换匹配子集为 INT3/INT2，量化一阶近似的有效性边界随扰动严重度变化。

## 实验设计与结果 (Experiments & Results)

- **设置**：ResNet-18、MobileNetV3-Small（主）、MobileNetV2（外部 CNN 检查）、DeiT-Tiny（跨家族 transformer）；Imagenette 数据集；weight-only PTQ（FP32/INT8/INT4，对称 per-output-channel，激活全精度）；校准 64/32 张图，预测验证 512 张，分配再在全量 3,925 张验证；125 个异构混合精度配置；Spearman ρ + 5,000 次 paired bootstrap。
- **关键数字**：
  - 排序预测：ResNet-18 上可加函数敏感度与实现损伤的 KL/logit-MSE 相关 ρ=0.991/0.988，显著优于参数位移；DeiT-Tiny 达 0.9455/0.9653；孤立层-动作级 JVP 保真度 INT4/INT8 主区间 ρ=0.992/0.999（ResNet-18）、0.993/0.999（MobileNetV3-Small）。
  - 切向干扰（架构依赖）：MobileNetV3-Small 上把 KL/logit-MSE 相关从 0.705/0.762 提升到 0.776/0.802，ResNet-18/MobileNetV2 上中性，DeiT-Tiny 上反而从 0.946/0.965 降到 0.921/0.937（95% CI [−0.0519,−0.0007]）。
  - 一阶边界：JVP-vs-精确孤立 MSE 相关从 INT4 0.990 → INT3 0.887 → INT2 0.687；INT3 温和/中度替换仍保 93.3%/73.3% 配置保留 ≥50% FP32 Top-1，排序 ρ=0.829（KL）；精确直接向量复合在 INT3 达 ρ=0.915/0.977，反超 JVP。
  - 校准效率：ResNet-18 仅 4 张校准图即达平均 KL ρ=0.978，32 张 0.990（全量 64 张 0.991）。
  - 决策级：B=11 预算下函数分配用更少位（10.789 vs Hessian 10.982）同时 KL 降 22.3%、logit MSE 降 23%；但更高的全局秩相关不保证约束决策处处更优。

## 局限性与未来展望 (Limitations & Future Work)

- 一阶近似在 INT2 失效（ρ 跌至 0.687），极低位需非线性/二阶方法；且实验位宽只到 INT4 主配置 + INT3/INT2 压力测试。
- 实验限于小型网络（ResNet-18/MobileNetV2/V3-Small/DeiT-Tiny）与 10 类 Imagenette，未在 LLM 或 ImageNet-1K 全量任务上验证排序-决策迁移。
- 干扰项非可加，破坏了 knapsack 分解，如何高效利用跨层信息做分配仍是开放问题；LLM 级 JVP profile 的计算成本未讨论。

## 学术启发 (Takeaways for My Research)

1. **"同一个 J，不同的 M"**：函数敏感度与 CE-GGN 只差输出端度量，却可能给出不同排序——做敏感度分析时应先声明几何选择，并用 ρ 对照实现损伤验证代理质量。
2. **切向干扰是架构属性而非免费午餐**：在 depthwise 结构（MobileNetV3）上增强明显、在 transformer 上有害，提示跨层误差抵消/增强与网络深度和归一化方式耦合。
3. **校准效率的新证据**：4–32 张图即饱和（ρ 0.978→0.990），混合精度分配的校准成本远低于 AdaRound 类重建。
4. 可复现性强：JVP 可用 autograd 的 jvp/vjp 或手动 W_O 反传实现（LLM 场景下即 CATR 的敏感度公式），适合在 Qwen3-0.6B 上对比"函数敏感度 vs 参数范数 vs 实现 PPL 损伤"的排序一致性。
