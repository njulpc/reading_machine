# Certunda: Certified Rounding for Bit-Identical LLM Inference Across Independent Implementations

- **arXiv ID**: 2612.12468
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.LG（数值可复现性 / LLM 推理系统）
- **分析日期**: 2026-12-10

## 核心速览

- **研究主题**: 跨实现、跨硬件的逐比特一致（bit-identical）LLM 推理——用"正确舍入（correctly rounded）"规范替代"固定执行顺序"的确定性方案，并给出一个带证明的重计算机制（certified rounding）以保住 tensor core 速度。
- **一句话总结**: Certunda 规定"每个存储值都是其运算精确结果的一次舍入"，任何合规实现（不同 kernel、batch、并行度、GPU 厂商）产出相同比特；配合经硬件模型验证的误差界，仅 2–8% 的线性层输出需要重算，Llama-3.1-8B-Instruct 在 NVIDIA H100 与 AMD MI300X 上全模型逐比特一致，小批量解码认证开销 1.6–2.2×（FP64 精确累加快 6–144×）。

## 研究背景与动机 (Background & Motivation)

- LLM 系统的"同一函数"由多个独立组件计算：vLLM 生成 rollout、训练引擎重打分、不同厂商/代际 GPU、审计方在自己的硬件上重执行。它们以不同顺序累加相同的乘积，BF16 舍入会把末位差异放大成不同的存储值。
- 现有"确定性 kernel/批量不变"方案把一致性绑定在单一实现上——换 kernel、换 batch、换 GPU 即失效；训练-推理 log-prob 不一致会污染 RL 后训练。
- 后果具体化：vLLM 与 Hugging Face 在同一模型上 >90% 的 token log-prob 不一致；审计者无法区分篡改、bug 与数值噪声。

## 核心方法与创新点 (Methodology & Innovations)

1. **正确舍入规范（correctly rounded inference）**: 规定每个存储值 = 运算精确结果经一次舍入；实现自由（任意 kernel/分块/并行），只要结果落在规范内即必然同比特。规范同时明确了"哪些留给实现自由"的边界（§3.3），并为 Llama 系列给出完整舍入点清单（§3.4，附录 D）。
2. **认证舍入（certified rounding）**: 保留快速 tensor core 累加，用经实验验证的硬件分块误差模型给出严格误差界；界内即证明"已正确舍入"，界外才重算。文章论证了朴素最坏情况界为何失效（§4.2），给出 FP32-first 快路径（§4.3）、分块误差硬件模型（§4.4）与重算/分裂和/批处理三档策略（§4.5 Tiers，含 FP64-first 实例）。
3. **认证注意力（certified attention）**: 以整数 base-2 运行最大值（integer base-2 running max）使 FlashAttention 的 BF16 概率对 tiling 不变；对概率与输出分别认证（§5.3–5.4），并说明 FlashAttention kernel 需要改动的部分（§5.5）。
4. **成本模型（§4.6）与分析（§7）**: RQ1–RQ5 系统回答"多常需要重算/注意力多常重算/界是否成立/独立实现是否一致/成本多少"。

## 实验设计与结果 (Experiments & Results)

- **一致性（RQ4/RQ7）**: 整个 Llama-3.1-8B-Instruct 在 H100 与 MI300X 上跨 batch size、tensor parallel 度、解码模式产出相同比特；**MI300X 生成、H100 重打分的 RL rollout 每个 log-prob 都一致**，而 vLLM 与 Hugging Face 在 >90% token 上不一致。
- **重算率（RQ1/RQ2）**: 仅 **2–8%** 的线性层输出需要重算。
- **成本（RQ5）**: 小批量解码认证开销为同 kernel 无认证的 1.6–2.2×；大批量下借助 FP64 矩阵单元，认证舍入比精确累加快 6–144×（端到端，§7.6）。
- **注意力测量与全模型/RL rollout**: 实现含 chunk partials 组合、界与证书、独立第二实现、fused 原型与硬件模型验证（§6）。

## 局限性与未来展望 (Limitations & Future Work)

- 认证开销 1.6–2.2× 对成本敏感场景仍可观；作者寄望 FP64 矩阵单元普及与硬件趋势降低成本。
- 规范需要跨厂商共享与采纳——生态协议问题大于技术问题；"纯 FP64 为何不够"文中已有讨论（成本与速度）。
- 非数值来源的不一致（tokenizer、采样、外部状态）不在范围；规范只保证"舍入点之后"的一致。
- 目前完整验证集中在 Llama 架构，其他架构的舍入点清单需逐一制定（附录 D 给出 Llama-3.1-8B-Instruct 的清单模板）。

## 学术启发 (Takeaways for My Research)

1. **从"固定顺序"到"规定结果"的范式转移**具有普适性：凡多实现需一致的场景（RL 训练-推理、联邦推理、模型审计），"规范结果 + 认证重算"都比"锁定实现"更可扩展。
2. 对量化研究的隐性影响：极低比特量化引发的推理轨迹漂移（见本日 2612.11997、2612.12635）与数值噪声纠缠，认证舍入提供了把"算法误差"从"实现噪声"中剥离的工具。
3. 方法学上值得借鉴：用经验验证的硬件误差模型换取证明（validated hardware model → rigorous bound），是系统论文把工程直觉形式化的好范例。
4. 2–8% 重算率说明 FP32 张量核结果"几乎总是对的"——这本身就是对 BF16/FP32 混合推理栈可靠性的量化刻画。
