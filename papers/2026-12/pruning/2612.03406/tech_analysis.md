# MAB-Sparse: Accelerating MLLM Prefill via Modality-Aware Balanced N:M Activation Sparsity

## 核心速览

- **研究主题**：多模态大模型（MLLM）prefill 阶段的 N:M 结构化激活稀疏——首个针对 MLLM prefill 的 N:M 激活稀疏系统研究。
- **一句话总结**：通过诊断发现两个被忽视的问题（文本与视觉 token 依赖不同的重要通道且仅部分重叠；重要通道在局部 M 通道组内争夺固定保留名额），MAB-Sparse 提出模态感知通道重排（MCR，融合模态统计+权重敏感度在三处激活位点均衡分组）+头感知平衡分组（HBG，跨头分层分组）+融合 CUDA packing kernel，在 2:4/4:8/8:16 稀疏下平均保留率超最强基线 2.4–3.95 个百分点，batch 16 时 decoder-prefill 加速 1.62×。

## 研究背景与动机 (Background & Motivation)

MLLM prefill 要一次性处理全部视觉+文本 token，每个解码器层的线性投影成为主要瓶颈。N:M 激活稀疏（每 M 个连续通道保留 N 个重要激活）可用稀疏 GEMM 降本，但现有工作聚焦解码阶段或单模态 LLM；首个 prefill 方法 Amber Pruner 直接搬到多模态会掉点。作者对 Qwen3-VL-8B 的激活分析给出两个发现：(1) t-SNE 中文本与视觉激活分布明显分离，高重要通道仅部分重叠——模态无关的重要性估计无法同时保住两类关键信息；(2) 原生连续分组下，随评估范围从 top 1% 扩到 top 10%，重要通道保留率下降；同密度下从 8:16 收紧到 2:4（局部名额 8→4→2），保留率进一步下降——重要通道聚集导致组内竞争。因此 N:M 稀疏需要"模态感知重要性 + 平衡分组"双管齐下。

## 核心方法与创新点 (Methodology & Innovations)

1. **MCR（Modality-aware Channel Reordering）**：对 Attention Input、FFN Input、FFN Intermediate 三个激活位点，结合文本/视觉激活统计与线性层权重敏感度估计通道重要性，构造均衡重排组，把重要通道分散到不同局部组。
2. **HBG（Head-aware Balanced Grouping）**：利用头级重要性在共享的头内维度上构造分层跨头分组。
3. **融合 CUDA packing kernel**：映射读取（按重排索引）+动态 Top-N 选择+稀疏打包，直接喂 CUTLASS sparse GEMM 执行；离线重排分组 + 在线动态打包，覆盖全部四个激活位点。
4. **系统定位**：offline 分组一次完成，online 每请求只做 packing，开销随 batch 摊薄。

## 实验设计与结果 (Experiments & Results)

- **设置**：Qwen3-VL-8B/32B、LLaVA-OneVision-8B、Qwen3-VL-30B-A3B（MoE）；九个多模态基准；Native Top-k/Wanda/Amber Pruner 基线；RTX 4090 BF16。
- **关键数字**：
  - 8B 模型：平均保留率比最强基线高 2.63 个百分点；最 restrictive 的 2:4 下 LLaVA-OneVision +3.52、Qwen3-VL +3.30；MME +120.5/+104.7、MMStar +3.00/+3.80、MathVista +2.7/+4.4（相对最强基线，2:4）。
  - Qwen3-VL-32B：保留 95.02–97.04% 稠密性能，比最强基线 +2.55 点（2:4 下 +3.95）；MMMU/MMStar/MuirBench/MathVista 分别 +3.66/+3.66/+3.58/+3.30。
  - Qwen3-VL-30B-A3B（MoE）：2:4/4:8/8:16 保留 92.57/95.19/96.19%（vs Amber Pruner 90.02/93.58/94.48%）。
  - 速度（Qwen3-VL-8B，2:4，RTX 4090）：batch 16 decoder-prefill 1.61–1.62×、TTFT 1.38–1.39×；batch 1 仅 1.04–1.05×——大 batch 摊薄 packing 开销。
  - 校准鲁棒性：校准集 32→4,096 精度稳定；2,048 样本时 GQA 56.85%（只比 4,096 差 0.20 点）。
- **注意**：2:4 下仍有 5–7.4% 性能损失，稀疏不是无损的；加速主要来自稀疏 GEMM，prefill 占比越高收益越大。

## 局限性与未来展望 (Limitations & Future Work)

- batch 1 加速仅 1.05×，收益高度依赖 batch 与序列长度；packing 开销在小 batch/短序列下吃掉大部分收益。
- 通道重排是离线静态的，对分布外数据/新任务的适应性未验证；校准集虽 32 样本即可，但模态权重等超参敏感。
- 只激活稀疏（不动权重），与权重量化、KV 量化的联合收益未探索；MoE 的 expert 维度特异化分组未深挖。
- 评测限于 8B–32B VLM，未测更长的视频/文档 prefill。

## 学术启发 (Takeaways for My Research)

1. **模态分离的激活统计是 MLLM 压缩的标配先验**：文本/视觉通道仅部分重叠这一观察，对所有激活类压缩（稀疏、量化、KV 分组）都有指导意义——"混合统计"会系统性偏向某模态。
2. **"组内竞争"视角**：N:M 稀疏的损失机制是重要通道聚簇+局部名额有限，平衡分组/重排是通用解法，可迁移到量化分组（如 2612.04275 CATR 的 token regrouping 同理）。
3. **kernel 决定上限**：paper claim 必须绑定稀疏 GEMM 生态（CUTLASS），且要如实报告 batch 1 收益（1.05×）——部署场景决定收益。
4. 复现可行：MCR/HBG 都是离线 numpy 分组+重排，CUDA kernel 可先用 dense 模拟精度收益。
