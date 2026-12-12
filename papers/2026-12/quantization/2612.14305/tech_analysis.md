# Price, Don't Erase: An Amplitude Budget That Generalizes Per-Token Normalization

- **arXiv ID**: 2612.14305
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.LG（量化友好架构 / 归一化设计）
- **分析日期**: 2026-12-11
- **分析级别**: 精读（quantization）

## 核心速览

- **研究主题**: Transformer 逐 token 归一化（RMSNorm/LayerNorm）把激活投到固定半径超球面、抹掉幅度信息，导致优化器在因果注意力的 position-0 结构不动点"免费"存放无界激活 outlier（attention sink 的振幅成分），而这正是 naive 低比特量化崩溃的根源；论文提出单参数"幅度预算"泛化逐 token 归一化。
- **一句话总结**: 对 19 个公开 checkpoints（Pythia/OLMo/Qwen3/Gemma-2/3/Mistral/Llama-3/DeepSeek-V3，至 32B）的调查表明：所有 residual write 未归一化的模型都存在 15–513× 的 first-token 振幅 outlier，约束 write 的模型（Gemma）则没有；作者证明量化崩溃由 outlier 极端幅度驱动（而非其收到的注意力），提出 **AnchorNorm**——用 BOS token 的 RMS 作参考、把每 token 增益软约束在 [e^{-A}, e^A]（默认 A=1 nat）的参数无关归一化——训练出的模型在真实 int8 kernel 的 naive per-tensor W8A8 下存活（0.78B 损伤 +0.10 bpb vs 基线 +1.19 bpb，7.0–12× 改善），同时残差流有效 rank 提升数倍、预训练 loss 还有 0.2–0.5% 的小幅改善。

## 研究背景与动机 (Background & Motivation)

- 逐 token 归一化（LayerNorm/RMSNorm）是事实标准，但它把每个 token 投到固定半径超球面：幅度信息在 read 处被抹除、训练 loss 对它零定价，优化器便把一个无界 outlier 存放在因果注意力 position-0 的结构不动点（attention sink）。
- 整个 outlier 感知量化框架生态（LLM.int8、SmoothQuant、AWQ 等）很大程度上就是为绕开这些 outlier 而存在；作者要追问：outlier 是注意力的必需品吗？能不能从架构上根治？
- 对公开模型的系统性测量：无 write-norm 的家族（Pythia、OLMo-1、Qwen3、Mistral、Llama-3、DeepSeek-V3）first-token 振幅比达 160–338×（Qwen3、Mistral、Llama-3、DeepSeek 甚至 186–513×），且 **outlier 是"长出来的不是天生的"**（Pythia-410M 从 1.5× 单调涨到 51×，OLMo-1-7B 从 2× 到 340×，过训练继续放大）；有 write-norm 的 Gemma-2/3 完全没有 sink，OLMo-2/3 把振幅压在 1.3×。说明病根在 **write 侧自由度**，read 侧归一化只是掩盖。

## 核心方法与创新点 (Methodology & Innovations)

1. **机制分解（§2）**: 把"sunk"拆成两个可分离成分——**幅度伪影**（outlier，免费供给）与 **valve 功能**（attention 质量在 position-0 的汇聚，注意力权重和为 1 的结构需求）。干预实验证明二者因果解耦：只加 write-norm 能消掉 sink（21.9×→2.1×）但 valve 质量只恢复一半；论文目标是"压幅度、留 valve"。
2. **单参数幅度预算（§3）**: 定义预算 A（单位 nat），每 token 增益 g_t 经软约束 ĝ_t = exp(A·tanh(log g_t / A))，即 log-gain 被限在 [−A, A]；**A=0 退化为 RMSNorm（幅度全抹除），A=∞ 为无界 read（x_t/c）**。逐 token 归一化只是该设计空间的一个角点。
3. **AnchorNorm（A=1 默认，免调参）**: 参考 c 取 BOS token 的 RMS——因果 LM 中 position-0 只 attend 自己、是输入无关的结构不动点。自调节机制：divisor 是参考 token 自身幅度，放大 sink 会压低其他所有 token 的 read 增益（∂log ĝ_t/∂log c = −sech²(log g_t/A)，而 RMSNorm 恰为零）——"建 sink 不再免费"，但不是 clamp（保留建的动机，只是定价）。
4. **参考必须是结构不动点**：对照实验里内容 token 锚 (+0.0021 bpb)、全序列均值 (+0.0022)、因果滑动均值 (+0.0018) 全部输给 BOS 锚 (−0.0028, 3/3 seeds)；池化稀释自调节 ~T 倍会翻转符号。方法仅限因果 LM（双向架构无此固定点）。
5. **O(L) 部署成本、导出时常数化**: 因 ĝ_0=1 且 position-0 不读其他 token，每层 rms(x_0) 是模型常数——L 个浮点随模型导出；StreamingLLM 只需保留 position-0 的 KV，滑动窗口/chunked prefill/缓存驱逐都不影响参考。代价是必须有 BOS token 在 position 0。

## 实验设计与结果 (Experiments & Results)

- **调查规模**: 19 个公开 checkpoints + TinyLlama 阶梯；两统计量：first-token RMS 与参考 RMS 之比、valve 质量（position-0 注意力质量占比）；归一化类型按 read/write 双侧分类（read 侧 RMSNorm 免费，write 侧区分 head-wise/sandwich/reordered）。
- **控制干预**（ReLU² 配方、d12、3 seeds，表 2）：RMSNorm 基线 sink 比 64.7×、INT8 naive per-tensor W8A8 损伤 **+0.132 bpb**；两种 write-norm 消掉 sink 但表示只恢复一半（H(X) 1.9/5.2）；**AnchorNorm 同时落在两个前沿**：sink 64.7×→5.0×（0.48B: 160.6×→11.9×）、 trunk 有效 rank（participation ratio）2.6→8.3（d12）/1.7→4.2（0.48B）、INT8 损伤仅 **+0.019 bpb（7.0×）**，且 val bpb −0.0034（3/3 seeds 全赢）。
- **真实 int8 kernel（表 3，int32 累加）**: 0.48B 静态标定 per-tensor W8A8 损伤 +0.363→+0.079（加随机正交旋转 fold-in 后 +0.252→+0.016）；**0.78B 上 +1.19→+0.10**；d12 DCLM/FineWeb-Edu 语料 +0.211→+0.057 / +0.176→+0.056。每个 cell 的每个 seed AnchorNorm 都更好；模拟与真实 kernel 差距 <0.0024 bpb。
- **valve 存活验证**: d12 上 RMSNorm 与 AnchorNorm 平均都把 ~9% 注意力质量放在 position-0，BOS 振幅差 60×；query 与 position-0 key 的 cos 相似度 0.062 vs 0.063 不变。训练动力学上 valve 比振幅早出现 ~170 步（需求结构性在先，利用免费供给在后）。
- **规模阶梯（表 4，10.5M token 共享验证集）**: d8/d12/d16/0.48B/0.78B 及 2×LR、DCLM、FineWeb-Edu 共 8 个 cell 中 AnchorNorm val bpb 全部更低（−0.0015 到 −0.0041），幅度虽小但 3 seeds 一致；per-token 量化能闭合差距、确认 outlier 是机制。

## 局限性与未来展望 (Limitations & Future Work)

- 需要 BOS token 固定在 position 0（部分无 BOS 配方/某些多段拼接场景需适配）；方法限因果 LM。
- INT8 收益在 0.78B 规模验证，1B+ 与更低位宽（INT4/FP4）下的外推未测；per-token 量化仍能闭合大部分差距，意味着 AnchorNorm 的价值在"naive 量化可用"，而非替代细粒度量化。
- 参考向量是每层标量常数（L floats），但若未来架构抛弃 BOS/位置 0 语义需重新设计锚点。
- 与现有 outlier-aware 量化（SmoothQuant/AWQ）是正交还是替代关系未充分讨论——INT8 损伤 +0.10 bpb 对生产是否可接受取决于任务；对 4-bit 权重场景帮助有限（权重 outlier 是另一回事）。

## 学术启发 (Takeaways for My Research)

1. **"定价而非抹除"的设计哲学**: 把归一化看作幅度预算连续谱（A∈[0,∞]）是优雅的概念框架——RMSNorm 只是 A=0 角点。做量化友好架构设计时，"给自由度定价"比"消除自由度"更可持续（自调节 vs clamp 的对比尤其有说服力）。
2. **机制归因方法学**: 先做大模型动物园的横断面观察（19 checkpoints、read/write 双侧分类），找到"振幅随 write-norm 有无而分野"的代理变量，再做小规模控制干预（d8/d12 ReLU² 配方）——这种"观察-分解-干预"三步法值得在量化鲁棒性研究中复用。
3. **与量化直接相关的结论**: naive per-tensor INT8 的失败机制被精确定位为"单一通道极端幅度"而非注意力功能本身——这解释了为什么 per-token/per-channel scale（SmoothQuant 路线）有效，也提示未来 4-bit 激活量化的努力方向应是"训练期抑制 outlier 生成"而非"推理期绕开"。
4. **自调节归一化可能对 KV 缓存量化有外溢价值**: 残差流有效 rank 提升数倍意味着激活结构更"均匀"，对 KV/激活低比特化是好消息，可在 Qwen3-0.6B 级别快速验证。
