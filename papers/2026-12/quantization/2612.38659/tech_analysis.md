# TRPQuant: Token Rearrangement and Channel Pruning for Quantizing Large Vision-Language Models

- **arXiv ID**: 2612.38659
- **提交日期**: 2026-12-23（v1，abs 页 Submission history，2026-12-23 17:14）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-25
- **分析级别**: 精读（quantization）
- **证据边界**: 本分析基于 arXiv 官方 HTML 全文，所引数字与公式均可溯源至原文。

## 核心速览

- **研究主题**: VLM 低比特 PTQ：按通道能量集中度把 token 分为 Dense/Intermediate/Sparse 三组走差异化量化分支，并对稀疏 token 做通道剪枝同时削减计算量。
- **一句话总结**: 用"能量集中度"替代"模态标签"做 token 分组：Dense token 走全通道标准分支、Sparse token 剪除非活跃通道后走子空间稀疏分支、Intermediate token 双分支分解处理；W3A3 下 Qwen2.5-VL-7B 保住 FP16 的 94.1%（69.9 vs 74.3），且 Bit-FLOPs 较 FlatQuant 再降约 1/3。

## 研究背景与动机 (Background & Motivation)

VLM 的高内存与计算开销阻碍边缘部署，PTQ 是免重训练的主流手段。现有 VLM PTQ（VLMQ、MBQ、MASQuant、SplitQ、QIG 等）大多按**模态**划分 token——视觉与文本各用一套量化策略。作者观察到：模态内 token 的激活分布差异极大——Qwen2.5-VL-7B 第 11 块中 86% 的文本 token 呈稠密分布、85% 的视觉 token 呈稀疏分布，但仍有约 9% 的 token 呈中间态、约 5% 的 token 呈现"对面模态"的分布形态（表 1 给出三模型逐模态的三组占比，如 Qwen3-VL-8B 文本 87.1%/8.0%/4.9%，视觉 5.3%/10.5%/84.2%）。按模态"一刀切"既造成低比特下的精度损失，又迫使所有 token 都做全通道计算，产生冗余量化误差与冗余计算。

## 核心方法与创新点 (Methodology & Innovations)

1. **Token Rearrangement（TR）**：分两段。Phase 1（ACI，校准前一次性）：在全精度前向中收集激活 token，按能量集中度 r_i（top-ρ 通道能量 / 总能量）筛出稀疏 token 集合，对其逐通道取最大平方激活，选出活跃通道集 𝒜（|𝒜|=ρ·D_in）。Phase 2（校准与推理共用 𝒜）：按 r_i 与阈值 r_D=0.75、r_S=0.98 把 token 分为 Dense（r_i<r_D）、Intermediate（r_D≤r_i<r_S）、Sparse（r_i≥r_S）三组。
2. **Channel Pruning（CP）**：对 Sparse token 丢弃非活跃通道贡献，理论误差上界 ||X W − X_𝒜 W_𝒜,·||₂ ≤ √(1−r_S)·||X||₂·||W_Ā,·||₂——r_S≈1 时影响有限（式 8-9）。
3. **分支专属量化**：标准分支用全空间可学习变换 P₁∈R^{D×D}，稀疏分支在活跃子空间用 P₂∈R^{|𝒜|×|𝒜|}；Intermediate token 分解为 X^Ā（标准分支）+ X_𝒜（稀疏分支）双路求和（式 12）。变换矩阵沿用 FlatQuant 的可学习形式。
4. **训练配置**：128 条 ShareGPT4V-COCO 校准样本（seed 42），AdamW 15 epoch、batch 4、cosine 学习率 0.005→5e-6；权重 per-output-channel、激活 per-token 对称量化；P 的逆离线吸收进权重，在线只做激活变换。

## 实验设计与结果 (Experiments & Results)

- **主结果**：W4A8 下 Qwen2.5-VL-3B/7B 平均 70.3/74.1（FP16 为 70.0/74.3），BFs 较 FlatQuant 降 36.7%/34.1%；W4A4 下 69.2/73.7（FP16 的 98.9%/99.2%），BFs 仅 0.22×/0.21×，较 FlatQuant 高 1.7/1.2 点且成本低 38.9%/36.4%；W3A3 下 65.0/69.9（FP16 的 94.1%），把 FlatQuant 的 56.5/62.3 大幅拉高且 BFs 0.20×/0.18× 低于 FlatQuant 的 0.30×/0.27×。
- **Qwen3-VL**：W4A8 2B/8B 平均 68.9/74.3（FP16 69.2/74.1）；W4A4 8B 73.6（差 FP16 不到 1 点）；W3A3 2B/8B 为 59.0/69.1，保住 FP16 的 85.3%/93.3%，而 QuaRot/SpinQuant/FlatQuant 在 2B 上崩溃至 25-28 区间。
- **LLaVA-v1.5-7B/13B**：W4A4 13B 保留 FP16 的 99.4%（66.4 vs 66.8）；W3A3 60.0/63.2，基线全部大幅下降。
- **消融**：FlatQ 59.9 → +Modal 63.3 → +TR 68.0（+CP 后 67.7、BFs 0.27×→0.18×）——TR 优于模态划分，CP 几乎无损再减 1/3 计算。ACI 在不同校准规模下 Jaccard 相似度 ≥92.9%；ρ=5%、r_S=0.98、r_D=0.75 为默认；校准源换成 ScienceQA 平均 +0.5 点、活跃通道集 Jaccard 96.7%。
- **效率**：RTX 4090 上定制 W4A16 kernel 单层高至 4.06×（Qwen3-VL-8B 4096×4096）；Qwen2.5-VL-7B W4A4 端到端 prefill 2.60× 加速、显存 2.69× 下降、平均 73.7 对 FP16 74.3。

## 局限性与未来展望 (Limitations & Future Work)

- 自回归解码每步 token 很少，token 分类与重排的开销难以摊销，论文的 BFs/kernel 收益主要体现于 prefill；作者承认解码侧加速仍需硬件感知优化。
- 理论误差界（式 8）依赖 r_S 接近 1；阈值敏感性实验显示 r_S 降到 0.94 时 SciQA 从 81.1 掉到 68.1，分组阈值对精度仍敏感。
- 激活 online 变换引入额外内存流量；P₁/P₂ 双变换增加工程复杂度，非标准推理栈难以直接落地。
- 未来方向：硬件感知的 token 路由 kernel、把 TR 思想迁移到权重分组与 KV 缓存量化。

## 学术启发 (Takeaways for My Research)

1. "模态≠分布"的观察可推广到一切多源输入模型（音频、多图、工具输出）：任何粗粒度分组都应先验证组内同质性，能量集中度是比来源标签更本质的分组准则。
2. 量化与剪枝在此被统一为"token 级计算图路由"问题——分支化设计让精度策略和计算削减共享同一分组，是值得借鉴的联合优化视角。
3. 误差上界 √（1−r_S） 给出可控剪枝的理论抓手：校准期固定活跃通道集、推理期零成本复用，工程上极轻。
4. 证据边界：本分析基于 arXiv 官方 HTML 全文，数字与公式均引自原文第 4-5 节。
