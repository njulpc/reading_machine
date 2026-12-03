# Fine-Tuning Large Models on Smaller GPUs: Does Streaming the Model One Layer at a Time (Layer-Streamed QLoRA) Match Standard QLoRA?

## 核心速览

- **研究主题**：Layer-Streamed QLoRA（逐层在 CPU↔GPU 间搬运的 QLoRA 训练）与标准 QLoRA 的成对对照研究——内存省的代价是什么、结果是否"等价"。
- **一句话总结**：在 12 个配置（Phi-3/Qwen3/Qwen3.5，0.6B–32B，Dolly-15k 微调 3 epoch）上，流式版本与标准 QLoRA 的下游分数几乎一致（最大差距 GSM8K 0.0099、MMLU 0.0026，来自 Qwen3-0.6B），峰值显存每种配置都更低（Qwen3.5-27B 从 32.6 GB 降到 10.7 GB、Qwen3-32B 从 28.9 GB 降到 7.3 GB，使 24 GB 卡能训这两个大模型），代价是同卡训练慢 1.05×–4.99×；但 logits、梯度与权重更新在数值上并不相同。

## 研究背景与动机 (Background & Motivation)

QLoRA 把冻结权重压到 4-bit NF4，已大幅降低了微调显存，但大模型在 24 GB 消费级显卡上仍可能放不下。Layer streaming（Makazhan 2026 已在 4 GB 笔记本 GPU 上训 8B）把冻结解码层留在主机内存，LoRA 适配器/梯度/优化器状态留 GPU，前向时逐层拷入预分配 GPU 缓冲（可用 CUDA stream 预取下一层），反向时重新加载并重算每层冻结权重。问题是：这种执行方式改变是否影响训练结果？论文强调"loss 下降不证明梯度流正确"，需要系统对照。

## 核心方法与创新点 (Methodology & Innovations)

1. **12 配置成对对照**：Phi-3-mini(3.8B)/medium(14B)、Qwen3 0.6B/1.7B/4B/8B/14B/32B、Qwen3.5 2B/4B/9B/27B；同数据（Dolly-15k 指令对，2048 token 上限）、同超参（NF4 + bf16 计算、LoRA r=64 alpha=16 dropout=0.05、AdamW lr=2e-5、cosine、warmup 0.03、batch 1 × 累积 4、约 1 万步）；三个 Qwen3.5 模型用 seed 42 复现。
2. **多维度等价性度量**：MMLU（0-shot）与 GSM8K（5-shot 严格精确匹配，256 token 上限）；训练/评估 loss 相对差；权重空间（cosine、static CKA、Recall@5 行级对应）；激活空间（dynamic CKA，前 128 条训练指令）；执行级 logits 与梯度一致性（初始化检查：同一随机 LoRA 接到全新 NF4 基座，比较 5 步内 logits/梯度/loss 差异）。
3. **效率测量**：同卡（RTX 3090 24 GB）对比峰值显存与墙钟时间；两个最大模型的标准版用 A100-80GB 复跑对照，流式版仍用 3090；A100 上做大 batch 重验证（3.7 节）。

## 实验设计与结果 (Experiments & Results)

- **下游质量**：12 配置最大差距 GSM8K 0.0099、MMLU 0.0026（均为 Qwen3-0.6B），方向不一致；GSM8K 上两种微调在 4 个尺寸上都低于基座（如 Qwen3-8B 0.8499→0.8332/0.8370），疑为 Dolly 数据分布偏移，未分离该假设。有趣的测量 artifact：Qwen3-32B/27B 基座 GSM8K 反常低（0.6376/0.3472），排查发现 32B 全部 16 个错误答案都撞 256-token 上限且不含 <think> 块、27B 每个生成都以 <think> 开头——是评测上限而非能力问题。
- **种子敏感性**：2B/4B 上换种子的分数漂移（GSM8K 约 0.05）远大于方法差距（≤0.0061），方法差距在种子噪声下不可分辨；9B 上两者量级相当。
- **训练轨迹**：所有配置全程训练 loss 相对差 <2.2%（最大 2.19% 出现在 Phi-3-medium 第 140 步），最终评估 loss 相对差最大 0.28%、最小 0.006%。
- **权重/激活空间**：更新向量 cosine 仅 0.1848–0.7579、Recall@5 仅 0.0032–0.0631（更新方向很不相同），但 static CKA 0.8992–0.9843（结构相似）、dynamic CKA ≥0.92284（多数 ≥0.994）；Qwen3-0.6B cosine 最低（0.1848）而 dynamic CKA 最高（0.99997）——权重空间相似度不预测行为差异。
- **执行级一致性**：初始化检查中相同随机 LoRA 接到全新 NF4 基座，5 步内最大 logit 绝对差 0.5312–6.4844、最差梯度差 0.0040–0.0625、相对 loss 差 0.0065–0.1743；最终 checkpoint 最大 logit 差 0.7344–7.3125、最差梯度差 0.0496–0.7351——数值上不等价。
- **效率**：峰值显存全部下降（27B: 32.6→10.7 GB；32B: 28.9→7.3 GB）；同卡时间比 1.24×–4.99×（Qwen3 0.6B–14B，4B 处有小凹点 1.78×）；A100 大 batch 重验证显示开销随 batch 变化。

## 局限性与未来展望 (Limitations & Future Work)

- 数值不等价已被证实（logits/梯度差异明显），任务分数等价仅在 Dolly-15k + MMLU/GSM8K 这一组合上成立，作者明确建议用户在自己的任务上验证。
- 只测 batch 1（×累积 4），流式开销对 batch size 的依赖只在 A100 初步探索；传输与计算重叠的优化空间（预取、pin memory）未系统调优。
- GSM8K 基座分受 256-token 生成上限扭曲，评测协议敏感性（尤其是 reasoning 模型的 <think> 行为）提示 benchmark 结论需小心解读。
- 未报告流式训练的能耗与 CPU 内存占用上限。

## 学术启发 (Takeaways for My Research)

1. **"等价性"是多层的**：执行数值（logits/梯度）≠ 权重更新方向（cosine 0.18）≠ 激活结构（CKA 0.99）≠ 任务分数（差距 <0.01）——做系统级对照研究时应预先声明在哪一层claim等价，否则易被单一指标误导。
2. **种子噪声是方法差距的下界**：2B/4B 上种子间 0.05 的 GSM8K 漂移说明 <0.01 的方法差异在统计上不可分辨，论文的诚实报告（"not identical but closely matched"）是范本。
3. **内存-时间交换率可量化**：约 3 倍显存节省换 1.2–5 倍时间，对小 batch 推理卡训练场景是可行选项；结合梯度检查点（标准版也需重算激活）的对比表明两者代价结构不同。
4. 对 Qwen3-0.6B 这类小模型，流式收益小（差距反而最大），实用价值集中在 27B/32B 级显存放不下的场景；复现可用 bitsandbytes + 自定义层搬运循环在 24 GB 卡上验证 Qwen3-8B。
