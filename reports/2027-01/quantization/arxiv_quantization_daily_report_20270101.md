# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2027-01-01
- **运行日（R）**: 2027-01-02（本地时区 Asia/Shanghai；流水线跨午夜收尾，全部检索与分析按 R=2027-01-02 执行）
- **检索窗口**: R-3 ~ R-1 = 2026-12-30 ~ 2027-01-01（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入，公告日期不作依据）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2027-01-02

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 80 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1370 个 |
| 本次三天窗口 v1 候选总数 | 1145 篇（12-30: 515 / 12-31: 527 / 01-01: 103） |
| 关键词预筛命中并人工复核 | 237 篇（其中 5 篇为历史重复，已排除） |
| 零关键词命中标题逐条语义复核 | 908 篇（未新增入选） |
| 窗口内语义相关（复核后） | 78 篇 |
| 窗口内与历史重复的 ID（已排除） | 5 个：2612.46915、2612.46935、2612.47016、2612.47041、2612.47059 |
| 本次新增分析 | **73 篇**（量化 22 精读+复现 / 剪枝 2 / 蒸馏 13 / 其他 36 基础分析），与历史 1370 个 ID 交集为空（已程序化校验） |

**重复排除特别说明**：2612.47041（ZeroLattice）在语义复核阶段曾通过入选校验，提交前最终核验发现其已由昨日 feature/arxiv-daily-2026-12-31 分支完成 tech_analysis.md（基础分析），按规范从历史已分析集合中剔除，其精读、复现目录均已移除，不计入本次新增；该案例证明提交前"最终 ID 与历史集合交集为空"的强制校验有效。

**窗口说明**：运行日（本地周五）五分类 /new 页最新公告日覆盖 2026-12-30；v1=2026-12-30 候选 515 篇入选 29 篇、v1=2026-12-31 候选 527 篇入选 38 篇、v1=2027-01-01 候选 103 篇入选 6 篇（01-01 为元旦，arXiv 仍接收提交但量少）。

## 二、逐日分布与分类

- 新增按 v1 提交日：2026-12-30 → 29 篇；2026-12-31 → 38 篇；2027-01-01 → 6 篇
- 按类别：量化 22 篇；剪枝 2 篇；蒸馏 13 篇；其他 36 篇
- 按分析级别：六节深度精读 22 篇（全部 quantization）；三节基础分析 51 篇
- 跨月存放：papers/2026-12/ 67 篇 + papers/2027-01/ 6 篇；metadata 分月同构

## 三、论文总表（73 篇新增）

| arXiv ID | 标题 | 类别 | 级别 | v1 日期 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|
| 2612.47642 | NeoNTT: Unifying Spatial and NTT-Based Convolution for Quantized CNNs | 量化 | 深度精读 | 2026-12-30 | 8 | 8 | 8 | 5 |
| 2612.48743 | GGUFlash: An Inference Engine for Fast, Lossless Speculative Decoding of Quantized GGUF LLMs | 量化 | 深度精读 | 2026-12-31 | 8 | 7 | 8 | 6 |
| 2612.49790 | What Does a Compressed AI Safeguard Miss? Counting the Detections Lost After Quantization | 量化 | 深度精读 | 2026-12-31 | 7 | 5 | 8 | 6 |
| 2612.50003 | OARS-KV: Output-Aware Ranking with Query-Aware Static Allocation for Mixed-Precision KV Cache Quantization | 量化 | 深度精读 | 2026-12-31 | 8 | 8 | 8 | 6 |
| 2612.50015 | Does Calibration Data Matter for Static Key-Channel Selection in Mixed-Precision KV Cache Quantization? | 量化 | 深度精读 | 2026-12-31 | 7 | 6 | 7 | 7 |
| 2612.48034 | WaveFit: Wave-Aware Split Selection for INT4 KV-Cache Decode Attention | 量化 | 深度精读 | 2026-12-30 | 8 | 8 | 7 | 6 |
| 2612.49620 | ReCast: Compressing Recurrent Checkpoints with Three Inputs | 量化 | 深度精读 | 2026-12-31 | 7 | 7 | 8 | 5 |
| 2612.47407 | Neither Prefixes nor Expansions: Learning and Mixing Sparse Representations of Text Embeddings | 量化 | 深度精读 | 2026-12-30 | 7 | 7 | 8 | 6 |
| 2612.48059 | The Precision Trap in Continual Low-Precision Adaptation | 量化 | 深度精读 | 2026-12-30 | 7 | 6 | 8 | 6 |
| 2612.50566 | Low-Power GELU-Induced Dynamic Precision for Feed-Forward Networks in Transformers | 量化 | 深度精读 | 2026-12-31 | 7 | 7 | 8 | 5 |
| 2612.48228 | Not Every Loop Needs Every Bit: Adaptive Low-Bit Reuse for Looped Language Models | 量化 | 深度精读 | 2026-12-30 | 7 | 7 | 8 | 6 |
| 2612.49014 | Three Bits Are Enough: Training-Free Transform Coding of the Key-Value Cache | 量化 | 深度精读 | 2026-12-31 | 8 | 8 | 8 | 5 |
| 2612.50180 | AQSpike: Efficient FPGA Hardware Generation for Spiking Neural Networks | 量化 | 深度精读 | 2026-12-31 | 7 | 7 | 8 | 5 |
| 2612.48579 | MambaMolt: Low-Rank Recurrent State Truncation with Iterative SVD Update for Memory-Efficient Hybrid Mamba Inference | 量化 | 深度精读 | 2026-12-30 | 8 | 8 | 8 | 6 |
| 2612.50328 | EntroMCU: A Hardware-Algorithm Vision for LLM Inference on Microcontrollers | 量化 | 深度精读 | 2026-12-31 | 8 | 9 | 8 | 4 |
| 2612.50297 | Rounding Errors and Bit Allocation in Mamba Language Models | 量化 | 深度精读 | 2026-12-31 | 7 | 7 | 7 | 6 |
| 2612.47238 | Precision-Aware Training of Binary-Weight Classifiers on Coupled-Oscillator Ising Chips | 量化 | 深度精读 | 2026-12-30 | 8 | 8 | 9 | 3 |
| 2612.47715 | Quantisation Preserves Accuracy, Not Resistance to Pressure: A Four-Check Audit of Quantised Language Models | 量化 | 深度精读 | 2026-12-30 | 6 | 5 | 8 | 7 |
| 2612.50342 | MXFP4-BP211: Zero-Overhead Progressive Bit-Plane Decomposition for Per-Request Precision Scaling on Unified-Memory Blackwell MoEs | 量化 | 深度精读 | 2026-12-31 | 8 | 8 | 8 | 5 |
| 2612.50598 | Serving π0.5 on One Intel Arc Pro B70: Accuracy, Latency and Moving Scenes | 量化 | 深度精读 | 2026-12-31 | 8 | 8 | 7 | 5 |
| 2612.48467 | SphereRoute-Nano: Deploying a 63.5 MiB CPU-Native Hypersphere Router for Edge Routing and Local Wiki Retrieval | 剪枝 | 基础分析 | 2026-12-30 | 7 | 9 | 7 | 5 |
| 2612.50731 | PURGE: Extreme MoE Pruning via Joint Reconstruction with Functional Token Weighting | 剪枝 | 基础分析 | 2026-12-31 | 8 | 8 | 8 | 5 |
| 2612.47585 | Recovering Pruned MoEs by Adapting Expert Outputs | 蒸馏 | 基础分析 | 2026-12-30 | 7 | 7 | 7 | 5 |
| 2612.47972 | Learning from Reflection: On-Policy Self-Distillation for Text-to-Image Generation | 蒸馏 | 基础分析 | 2026-12-30 | 8 | 7 | 8 | 5 |
| 2612.47028 | Towards Efficient Consistency Models via Variance-Reduced Distillation | 蒸馏 | 基础分析 | 2026-12-30 | 8 | 7 | 8 | 5 |
| 2612.49851 | Fiber-wise Wasserstein Gradient Flow Distillation for One-step Generation with Concept Unlearning | 蒸馏 | 基础分析 | 2026-12-31 | 8 | 7 | 9 | 4 |
| 2612.49813 | Tikhonov Adapters: Backpropagation-Free Adaptation of Large Language Models via Self-Distillation | 蒸馏 | 基础分析 | 2026-12-31 | 7 | 7 | 8 | 6 |
| 2612.47627 | PA-Tree: Sparse CDF Distillation for Sampling-Aware Speculative Decoding | 蒸馏 | 基础分析 | 2026-12-30 | 8 | 7 | 8 | 5 |
| 2612.47858 | ADAPTIVE: Geometry-Aware Compression for Offline Distillation | 蒸馏 | 基础分析 | 2026-12-30 | 7 | 8 | 7 | 5 |
| 2612.49651 | How Much of the Teacher Survives? Student Capacity and Transfer Data in Distilling Anti-Spoofing Capability from XLS-R | 蒸馏 | 基础分析 | 2026-12-31 | 7 | 6 | 7 | 6 |
| 2612.47240 | Dory2.0 4B: A Looped Language Model That Teaches Itself | 蒸馏 | 基础分析 | 2026-12-30 | 8 | 7 | 8 | 4 |
| 2612.47734 | How Much Speedup Is Left for Speculative Decoding on MoE Models? | 蒸馏 | 基础分析 | 2026-12-30 | 7 | 6 | 7 | 6 |
| 2612.49951 | DChord: Schema-Aware Speculative Decoding for Structured Generation | 蒸馏 | 基础分析 | 2026-12-31 | 8 | 7 | 8 | 5 |
| 2612.49677 | Overthinking Contagion Collapse: Finite-Budget Thinking-Mode Distillation Failure and Zero-Teacher RL Recovery | 蒸馏 | 基础分析 | 2026-12-31 | 6 | 6 | 8 | 4 |
| 2612.50068 | Turning Disagreement Into Supervision: Clipped-Token Suppression in On-Policy Self-Distillation | 蒸馏 | 基础分析 | 2026-12-31 | 7 | 6 | 8 | 5 |
| 2612.49553 | When to Resize, When to Prune? Training-Free Visual Token Compression via Rate-Distortion Routing and On-Manifold Selection | 其他 | 基础分析 | 2026-12-31 | 8 | 8 | 8 | 6 |
| 2612.48193 | Prune in Token Space, Recover in Logit Space: Residual Visual Compression for Efficient Diffusion VLMs | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 8 | 5 |
| 2612.50011 | Blind Drift: Visual Token Compression Pushes Video-LLMs Toward Answering Without Seeing | 其他 | 基础分析 | 2026-12-31 | 7 | 6 | 8 | 6 |
| 2612.47583 | ClipForest: Exploiting Anatomical Continuity for Visual Token Compression in 3D Medical Images | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 7 | 5 |
| 2612.48955 | ResAR: Efficient Residual-Centric Inference for Spacetime Autoregressive Video Generation | 其他 | 基础分析 | 2026-12-31 | 8 | 8 | 8 | 5 |
| 2612.48432 | PhysCache: Training-Free Physics-Aware KV Cache Compression for Spatiotemporal Forecasting | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 7 | 6 |
| 2612.50393 | Share the Cache, Rewrite the State: Early-Exit Prefill for Hybrid Linear-Attention LLMs | 其他 | 基础分析 | 2026-12-31 | 8 | 8 | 8 | 5 |
| 2612.48839 | InvariKV: A Fast, Bit-Reproducible Inference System for Long Reasoning Chains | 其他 | 基础分析 | 2026-12-31 | 8 | 7 | 8 | 5 |
| 2612.50290 | From Adjacency to Similarity: Mitigating Periodic Weak Spots in Compressed Sparse Attention Indexers | 其他 | 基础分析 | 2026-12-31 | 7 | 7 | 7 | 6 |
| 2612.47797 | BrowSA: Semantic Aware Sparse Attention for Web Agents with KV cache packing | 其他 | 基础分析 | 2026-12-30 | 7 | 8 | 7 | 6 |
| 2612.49771 | Timetable: Serving LLM Agents with Efficiency Contexts | 其他 | 基础分析 | 2026-12-31 | 8 | 8 | 8 | 5 |
| 2612.49335 | Assayer: Aggressive Compilation, Conservative Release for Tool-Using LLM Agents on Edge Devices | 其他 | 基础分析 | 2026-12-31 | 8 | 8 | 8 | 4 |
| 2612.48768 | Simeron Recall pairs dual-plane retrieval with encrypted and one-bit memory | 其他 | 基础分析 | 2026-12-31 | 7 | 8 | 7 | 3 |
| 2612.47674 | Elastic Unified-Memory Co-Packing: Bidirectional KV-Sandbox Slab Swapping and Lifecycle-Aware Admission for Local AI Agent Fleets | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 8 | 4 |
| 2612.48999 | Reprise: Adapting Post-Trained Reasoning Language Models for Looping | 其他 | 基础分析 | 2026-12-31 | 7 | 7 | 8 | 5 |
| 2612.48144 | Unified video compression for human and machine vision | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 7 | 4 |
| 2612.47693 | ByteHand: How Many Bytes Do We Need for 2D Hand Pose Estimation? | 其他 | 基础分析 | 2026-12-30 | 8 | 9 | 8 | 5 |
| 2612.48925 | Learning What to Keep: Online Semantic Retention for Long-Horizon LLM Contexts | 其他 | 基础分析 | 2026-12-31 | 8 | 7 | 8 | 5 |
| 2612.50232 | Cache Complete Cone Prefill for Local-Attention Decoders | 其他 | 基础分析 | 2026-12-31 | 8 | 8 | 7 | 5 |
| 2612.50343 | Decoupling Time and State: Non-Autonomous Semi-Linear Caching for Diffusion and Flow Transformers | 其他 | 基础分析 | 2026-12-31 | 7 | 7 | 8 | 5 |
| 2612.50550 | A 60.6 mW 0.386 mm^2 Automatic Speech Recognition Accelerator with K/V Local Token Merging and Phase-Aware Scheduling | 其他 | 基础分析 | 2026-12-31 | 8 | 9 | 7 | 3 |
| 2612.49216 | SLMCoach: Context-Adaptive LM-Head Caching with Cross-Turn Reuse for Efficient Small Language Model Inference | 其他 | 基础分析 | 2026-12-31 | 8 | 8 | 7 | 5 |
| 2612.48709 | Cache Once, Adapt Loops in Looped Diffusion Language Models | 其他 | 基础分析 | 2026-12-30 | 7 | 8 | 7 | 5 |
| 2612.48623 | CacheUp: Incremental Cache Transfer When Hybrid Language Models Take Turns | 其他 | 基础分析 | 2026-12-30 | 8 | 7 | 7 | 5 |
| 2612.50670 | Smaller Classifiers, Same Decisions: When Does Compression Save Work? | 其他 | 基础分析 | 2026-12-31 | 7 | 6 | 8 | 6 |
| 2612.48556 | Binary Attention: Towards Computationally Efficient Large Language Models | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 8 | 5 |
| 2612.47859 | Red-Teaming Reasoning Monitors by Compressing Hidden Scratchpads | 其他 | 基础分析 | 2026-12-30 | 7 | 6 | 8 | 5 |
| 2612.48325 | ProCal-Omni: Zero-Eviction Calibration for Duration-Driven Modality Starvation in Audio-Visual LLMs | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 7 | 4 |
| 2612.48986 | Letting LLMs' Own Predictions Guide Context Compression through Attention Write Projections | 其他 | 基础分析 | 2026-12-31 | 8 | 7 | 8 | 5 |
| 2612.49230 | TokenDSP: Training-Free Prompt Compression via Spectral Residual and Information-Theoretic Analysis of Token Embeddings | 其他 | 基础分析 | 2026-12-31 | 8 | 8 | 8 | 6 |
| 2612.50036 | Routing by Block Summaries Can Miss High-Scoring Keys in Compressed Sparse Attention | 其他 | 基础分析 | 2026-12-31 | 6 | 5 | 7 | 7 |
| 2612.50540 | BB-GRPO: An Uncentered Brevity Bonus for Chain-of-Thought Compression | 其他 | 基础分析 | 2026-12-30 | 7 | 7 | 8 | 5 |
| 2612.50965 | Tangra: Adaptive Bidirectional Activation Compression for Attention-FFN Disaggregated MoE Serving | 量化 | 深度精读 | 2027-01-01 | 8 | 8 | 9 | 4 |
| 2612.50850 | The Gauge of Low-Precision Fast Matrix Multiplication | 量化 | 深度精读 | 2027-01-01 | 7 | 6 | 8 | 6 |
| 2612.51084 | Understanding the Principles and Techniques of Efficient LLM Inference | 其他 | 基础分析 | 2027-01-01 | 8 | 7 | 8 | 6 |
| 2612.51096 | Scaffolding Compression, Not Latent Composition: Controlled GRPO Token Squeezing on a Variable-Loop Transformer | 其他 | 基础分析 | 2027-01-01 | 7 | 7 | 8 | 5 |
| 2612.50992 | OmniPlex-RL: Context Compaction for Native Omni-Modal Agentic Reinforcement Learning | 其他 | 基础分析 | 2027-01-01 | 8 | 8 | 8 | 4 |
| 2612.51042 | Peacodec: Automatic Compressor Discovery with AI | 其他 | 基础分析 | 2027-01-01 | 8 | 9 | 9 | 3 |

评分（1-10）依据见第五节；分析全文见 papers/<YYYY-MM>/<类别>/<arxiv_id>/tech_analysis.md。

## 四、新增论文一句话结论（73 篇，22 篇精读在前）

- **2612.47642** NeoNTT: Unifying Spatial and NTT-Based Convolution for Quantized CNNs：NeoNTT 用单模数模-(2^24+1) NTT 与打包 INT8 空间卷积共享 256 个 DSP 阵列，配零 DSP 的在线滤波器生成器与硬件范围检查回退，在 190 MHz Xilinx XC7Z100 上以单比特流支持 15 个 CNN 的 17 种配置，混合域执行对纯空间执行取得 1.29 倍几何平均加速，全部 FPGA 回读与空间 INT8 参考逐字节一致。
- **2612.48743** GGUFlash: An Inference Engine for Fast, Lossless Speculative Decoding of Quantized GGUF LLMs：GGUFlash 以加载期 INT8 tensor-core 权重重打包 + 行不变归约 + 位置键控采样 + tape-and-fold 循环状态回滚，在 H100 上对密集/Gated DeltaNet 混合/MoE 三类架构实现比 llama.cpp 最高 6.21 倍、比其原生 DFlash(2) 高 1.29–1.88 倍的无损投机解码，5,040 组贪心对 100% token 一致。
- **2612.49790** What Does a Compressed AI Safeguard Miss? Counting the Detections Lost After Quantization：对 Llama Guard 4 12B 的 W4A16/W8A8 两个量化版在 39 个任务 99,531 条提示上做逐对决策比对，4-bit 版漏掉参考模型抓到的 27,688 条不安全提示中的 1,150 条（4.15%）而总数只显示 0.97% 的损失，且聚合分数允许的损失区间宽到 1%–27%，论文结论是：量化安全模型上线前必须做逐对审计而非只看 F1。
- **2612.50003** OARS-KV: Output-Aware Ranking with Query-Aware Static Allocation for Mixed-Precision KV Cache Quantization：OARS-KV 用输出感知评分 ERS（利用不依赖下一 token 的那部分损失变化选通道）+ 查询感知静态预算分配，仅以 0.19 bit/key 元素的额外开销挽回均匀 2-bit 量化 NLL 增幅的 72%，在 1–1.7B 三个模型族上 worst-case 困惑度差距 1.1%（最强对手 2.2%），7–8B 模型上 worst-case 差距缩到 0.3–0.7%。
- **2612.50015** Does Calibration Data Matter for Static Key-Channel Selection in Mixed-Precision KV Cache Quantization?：对三个小型指令模型与两个 7–8B 模型，用网络文本校准的静态通道掩码跨代码/数学/对话域迁移时困惑度变化极小（最大预算下 9 个模型-域组合中 8 个在 ±0.5% 内），但随机 token 校准会涨困惑度 2.7–12.5%、passkey 测试掉 3.9–14.2 个百分点——校准域不重要，"校准数据像真实激活分布"才重要。
- **2612.48034** WaveFit: Wave-Aware Split Selection for INT4 KV-Cache Decode Attention：WaveFit 用小线程块把 H200 上并发块数翻倍，并以"波感知 split 选择"给长序列分更多块、预测额外波与归约开销何时值得，在 94 个混合长度大批次上取得对 FOSCAR 中位 2.87 倍内核加速（有效 KV 带宽 1.56→3.89 TB/s），在 vLLM 中长上下文占满 KV cache 时吞吐为 FOSCAR 的 1.65–1.85 倍。
- **2612.49620** ReCast: Compressing Recurrent Checkpoints with Three Inputs：ReCast 以"三输入预测 + 学习校正 + 自适应 per-head 尺度 + 异常值稀疏保护"的 checkpoint 编解码器，在 Qwen3.5-2B 上比双轴 4-bit 量化器少 40% 循环状态存储（1.50 vs 2.50 MiB）且平均总变分低 29.6%，实测 next-token 精度差 0.12 个百分点以内、top-token 一致性反升 1.02 点；2.5 GiB 受限打分队列吞吐 +5.4%、p95 延迟 388→362 ms。
- **2612.47407** Neither Prefixes nor Expansions: Learning and Mixing Sparse Representations of Text Embeddings：Sparsified Expert（SE）用加权 top-k 目标在原始维度内训练轻量适配器即可得到弹性稀疏表示（每个专家头仅 2.10M 参数，占骨干 0.4%），超低端维度下超过前缀/高维扩展方法；Mixture of Representations from Sparsified Experts（MORSE）混合多个 SE 在多语言等跨任务上恢复通用性，揭示"稀疏度-通用性"Pareto 前沿。
- **2612.48059** The Precision Trap in Continual Low-Precision Adaptation：论文证明持续学习更新幅度通常只有末位单位（ULP）的几十分之一到几百分之一，折叠进基权重网格会把更新清零（最近舍入在 bf16 下抹掉 92.0–92.8% 条目、FP8 下 99.3–99.5%）或向受保护子空间注入方差（随机舍入）；解法是冻结量化基权重、把更新保存在未折叠的 fp32 低秩 bank（rank 16 + QR-SVD 合并），保护子空间泄漏近 10⁻¹⁵、仅增加约 1.2% serving 显存。
- **2612.50566** Low-Power GELU-Induced Dynamic Precision for Feed-Forward Networks in Transformers：在 FFN1 上先把 INT4 部分和与阈值比较，落入"误差衰减区（EAZ, x<-0.5，覆盖约 70% 预激活值）"就直接用低精度结果、跳过 LSB 高精度计算；FFN2 则对小幅值激活做门控低精度；在 GPT-2/Phi-1.5/GPT-J/Whisper 上消除至多 93%（FFN1）与 68%（FFN2）高精度计算、等效 MAC 降到 0.39–0.59×、PE 功耗 0.6–0.8×、解码访存降 27.25–40.25%，精度几乎无损。
- **2612.48228** Not Every Loop Needs Every Bit: Adaptive Low-Bit Reuse for Looped Language Models：EchoQuant 发现共享权重最低比特对层输出的修正在连续 loop 间高度相似，可让后续 loop 复用早前修正而不重读这些比特；4-bit 模型的每 loop 读取预算可在 3–4 bit 间调节，四模型三量化方法上平均每 token 共享权重读取减 13.7%、平均精度仅降 0.33 个百分点，GPU 实现对 3-bit Humming 最高 2.80 倍解码加速。
- **2612.49014** Three Bits Are Enough: Training-Free Transform Coding of the Key-Value Cache：FaP 学习每层多个 PCA 基、按 token 选残差最小的基编码（K 在兼容 RoPE 的坐标系中并按 query 使用方向加权），系数在 0–8 bit 间按 Lagrangian 规则分配、每份元数据都计入预算；3-bit 下 LongBench 答案一致性 73.0–83.1%（最强已发布变换编码器 AATC 57.7–75.7%），官方分数与未压缩模型无显著差异，常驻 cache 仅为 fp16 的 0.19。
- **2612.50180** AQSpike: Efficient FPGA Hardware Generation for Spiking Neural Networks：AQSpike 学习循环状态转移内突触权重与神经元状态的异构定点表示，编译器生成全展开或时分复用同步数据流（分布式算术、稀疏感知 LUT6 打包、目标感知三值加法器融合），五个基准上完整测试集 RTL 仿真与量化软件模型比特精确一致；MNIST/AudioMNIST/SHD 上 DSP-free 设计延迟 0.17–2 μs；ADC2021 62.5 ns 延迟、84.7% 平均 AUC，LUT/FF 比前作少 80% 以上。
- **2612.48579** MambaMolt: Low-Rank Recurrent State Truncation with Iterative SVD Update for Memory-Efficient Hybrid Mamba Inference：MambaMolt 用标量衰减 + rank-one 写入通过增量 SVD（KF2 Jacobi 核）免稠密重建地更新低秩因子，配合 Readout-Weighted Truncation（RWT，校准使能时按未来读出重要性加权）与 Head-Wise Rank Calibration（HRC，按头敏感度分配秩），在 1.3–2.0 有效 bit/状态元素下，64K 检索与四任务平均推理精度分别保持在 FP32 Dense 的 0.25 与 2.0 个百分点以内；平均秩 4 
- **2612.50328** EntroMCU: A Hardware-Algorithm Vision for LLM Inference on Microcontrollers：EntroMCU 提出三值 GEMM 内核 + 熵编码权重传输、KV 感知的 SRAM/HyperRAM/Flash 内存管理、以及 ExecuTorch 图改造三件套，使 Gemma 3 270M 级模型在 MCU 级硬件上的部署从"只有 <15M 参数 TinyStories 玩具模型"走向真实预训练模型。
- **2612.50297** Rounding Errors and Bit Allocation in Mamba Language Models：比较了 Fisher 计分中三种误差分组方式（Diagonal 逐权重、Row 按输出行、Block 按功能块），在 Mamba-1 上按行分组改善 next-token 预测、Mamba-2 2.7B 上顺序反转；恢复 gate/value 权重精度可回收 0.299 nats 损失中的 0.285；Hadamard 旋转后行分组重新占优；ARC-Easy 上两种分配准确率仅差 0.28 个百分点，却使六题之一的答案不同。
- **2612.47238** Precision-Aware Training of Binary-Weight Classifiers on Coupled-Oscillator Ising Chips：PrecIsing 在 FPGA 上随机抽取训练子集、计算特征相关性，用无乘法的随机舍入使缩放后系数在期望上被保持，再以集成投票吸收舍入方差；在两个 MNIST 数字对任务上 96 个芯片训练模型与软件 STE 训练精度差 0.8 个百分点以内，训练速度快 900 倍、能耗低五个数量级（预提取特征加载后）。
- **2612.47715** Quantisation Preserves Accuracy, Not Resistance to Pressure: A Four-Check Audit of Quantised Language Models：对 7 个 Llama/Qwen 模型的 61 个量化文件（GGUF Q8_0/Q6_K/Q4_K_M、官方上传、GPTQ、AWQ、FP8）做四项检查，4-bit 文件在用户错建议下错误率中位漂移 4.0 个百分点（最多 26.4）而精度只变 0.6——答案双向翻转互相抵消；多数文件的漂移不超过同尺度随机权重噪声，机制是少数层权重改变对建议的"反应强度"，压缩文件内部编码仍然正确；作者主张部署前做行为审计。
- **2612.50342** MXFP4-BP211: Zero-Overhead Progressive Bit-Plane Decomposition for Per-Request Precision Scaling on Unified-Memory Blackwell MoEs：MXFP4-BP211 把原生 OCP E2M1 4-bit 权重转置为三个 64KiB 页与 128B 缓存行不相交的位平面（[hi2|mid1|fine1]），用 5 个 SWAR 逻辑运算直接重构进 Blackwell FP4 Tensor Core，以 0 额外 RAM/磁盘/CUDA 图实现每请求 2/3/4-bit 精度伸缩；实测熵审计排除无损 2–3 bpw 压缩（block-32 无损条件熵地板 3.6400 bpw），balanced（3.04 bpw）相对
- **2612.50598** Serving π0.5 on One Intel Arc Pro B70: Accuracy, Latency and Moving Scenes：vla.cpp SYCL 后端 + 图重放 + epilogue 融合使 B70 上 BF16 引擎延迟 52.8 ms（p50，10 步）；FoldQuant W4A4 前缀 + INT8 ViT 28.6 ms、再加为 B70 调的 2-bit 动作专家（W2A8，2.25 bit/权重）达 24.0 ms——比 RTX 5090 上 FlashRT BF16（27.4 ms，协议不同）还低 1.14×，LIBERO 标准成功率 98.1%（2,000 episode）不
- **2612.48467** SphereRoute-Nano: Deploying a 63.5 MiB CPU-Native Hypersphere Router for Edge Routing and Local Wiki Retrieval：SphereRoute-Nano 用词表剪枝的 multilingual-e5-small（保留 100,213 token，tokenizer RSS −73.8%、冷启动 3.47×）+ 五个 Q8_0 ProtoMoE 残差头 + 余弦 MenuFamiliarityGate，在 24,245 条 10 套件评测上达 80.50% micro / 64.43% macro（vs 17 倍大的 BF16 基线 82.38–82.82% micro），全套 Q4 路由器 1
- **2612.50731** PURGE: Extreme MoE Pruning via Joint Reconstruction with Functional Token Weighting：PURGE 对每层解一个流式二次代理的凸松弛（单次/成对删除精确、每 token 仅需两次额外专家评估），再用原生重路由下的贪心交换精炼，并以功能 token 加权（推理 token 与答案 token 不同权重、强调推理转折位置）平衡重构；极端剪枝下无重训练即超基线。
- **2612.47585** Recovering Pruned MoEs by Adapting Expert Outputs：用 next-token 知识蒸馏学习每保留专家一个通道尺度或 rank-one 修正并合并进权重；两者在所有配对运行中都优于路由器蒸馏，OLMoE 上 Rank-one KD 比 Router KD 在 held-out GSM8K 高 20.9 个百分点。
- **2612.47972** Learning from Reflection: On-Policy Self-Distillation for Text-to-Image Generation：T2I-OPSD 让当前模型兼任学生与自教师（自教师额外条件于学生生成图 + 文字反思），在共享的学生诱导状态上对齐速度预测，把图像级反馈变成稠密方向监督；配合参考中心残差蒸馏稳定训练，组合生成基准上取得领先且无额外采样步/推理内存。
- **2612.47028** Towards Efficient Consistency Models via Variance-Reduced Distillation：vrCL 用学生引导的样本对（student-guided sample pair）保证训练稳定，同时把教师评估从训练中消除，计算成本与训练时间大幅下降，100k 迭代即取得有竞争力的生成质量。
- **2612.49851** Fiber-wise Wasserstein Gradient Flow Distillation for One-step Generation with Concept Unlearning：DaF-Flow 把单步学生与多步教师的类条件分布对齐表述为纤维化的 Wasserstein 梯度流，每类独立传输；蒸馏通过把学生生成分布逐步输运到教师分布实现，概念遗忘通过把目标类分布重定向到参考类分布实现——同一框架内同时完成，无需额外的可训练 score/velocity 网络。
- **2612.49813** Tikhonov Adapters: Backpropagation-Free Adaptation of Large Language Models via Self-Distillation：Tikhonov 适配器是逐层轻量残差分支，仅由前向 pass 的隐层差分闭式解出；内存接近推理水平，上下文内化任务上比梯度基线快、峰值内存降 63% 且在多数基准更优；投机解码中其草稿器比 training-free 探针强、比梯度训练省 3.4× 内存与 5.6× 时间。
- **2612.47627** PA-Tree: Sparse CDF Distillation for Sampling-Aware Speculative Decoding：PA-Tree 蒸馏目标模型的 CDF（累计分布函数）到 16 个候选 token + 17 个间隙的稀疏结构上，推理时按目标随机抽样落在预测区间的位置给分支打分，动态规划分配 7 个验证节点；Qwen3.8-27B 九数据集 3,030 请求上，比 DSpine/DFlash2 原生链每轮提交 token 多 14.50%/16.15%，验证轮数少 12.66%/13.91%，每副本吞吐 +9.48%/+8.53%。
- **2612.47858** ADAPTIVE: Geometry-Aware Compression for Offline Distillation：ADAPTIVE 用学生 token 向量确定压缩引起的梯度误差，导出 checkpoint 间训练损失差异的尖锐界，据此选择保留哪些 token、如何在位置间分配存储；Qwen2.5-1.5B 上 12 字节/位置把预测散度比最强稀疏基线（Renormalized Top-4）降 77%，Pythia-1B 上只用 2.3% 预算存一个共享向量即降散度 20.7 倍。
- **2612.49651** How Much of the Teacher Survives? Student Capacity and Transfer Data in Distilling Anti-Spoofing Capability from XLS-R：冻结 XLS-R 1B 教师做任务无关表征蒸馏，固定教师监督预算下比较五种规模学生与 50–978 小时独立语音；学生容量主导：47M→315M 参数把对教师的 EER 差距从 4.6 缩到 2.1 个百分点，而 20 倍数据只改变至多 1.2 点；残差差距基准相关，315M 在 ASVspoof 2019 LA 接近教师半个百分点、In-the-Wild 持平，但 ASVspoof 2021 DF 与 ASVspoof 5 仍落后 3–6 点。
- **2612.47240** Dory2.0 4B: A Looped Language Model That Teaches Itself：Dory2.0 4B 混合 Gated DeltaProduct 与注意力、共享 recurrent 块每 token 应用 1–4 次，用自适应 delta 更新与 loop conditioning 支持单 checkpoint 多计算预算；深度蒸馏后每个 loop 数平均提升（1 loop 收益最大）；13 基准上 loop 1→4 平均 43.3→58.6，媲美近 9 倍总参数模型，输出长度 −44%；末 loop KV 缓存 + 自投机解码达 1.78× 解码吞吐。
- **2612.47734** How Much Speedup Is Left for Speculative Decoding on MoE Models?：对 6 个 MoE 与 4 个密集目标比较"草稿免费且全接受"的理想加速与真实草稿实现：理想下 MoE 达线性加速限的 50%（每 token 自选专家）/60%（同专家），密集目标 70–78%；真实草稿验证翻倍约多 1 个输出 token，但 MoE 实现加速掉 10%、密集 27B 涨 7%；全部专家卸载时缩短 DFlash 草稿反而 +45% 吞吐。
- **2612.49951** DChord: Schema-Aware Speculative Decoding for Structured Generation：DChord 的 PairDraft 只预测字段值与结束标记（由解码状态编码器按当前解码位置条件化），pair 状态机在预测边界注入 schema 决定结构；PairCut 在并发服务中把结构 token 视为确定，验证决策只针对值；Qwen3.5-4B/Qwen3.6-35B-A3B/Gemma4-12B 四任务并发 16 下比自回归最高 3.63× 吞吐、比最强投机基线高 1.63×。
- **2612.49677** Overthinking Contagion Collapse: Finite-Budget Thinking-Mode Distillation Failure and Zero-Teacher RL Recovery：在 Qwen3 0.6B–8B 上审计 <12% epoch、1k–4k token、严格 think 标签的 on-policy 蒸馏，发现 Overthinking Contagion Collapse：token 级 Exact-RKL 把 0.6B 的 MATH-500@2048 打掉 18–22 个百分点（跨 Reverse-KL/Forward-KL/JSD/过滤 OPD 全部成立），未闭合截断从 55.0% 升到 77.2–81.2%；固定前缀探针发现闭合前犹豫
- **2612.50068** Turning Disagreement Into Supervision: Clipped-Token Suppression in On-Policy Self-Distillation：逐点裁剪（pointwise clipping）把师生分歧转化为监督：分解为被裁 token 的抑制 + 剩余 token 的偏好匹配；在 Shortest Path 中性文本上，只恢复抑制一项即把 Qwen3-4B-Instruct-2507 准确率 +8.4 个百分点（偏好匹配只 +0.5）；学生熵界限制每位置抑制强度；抑制集中于高熵位置，三个程序任务 + 竞赛数学 + OLMo-3-7B-Think 上抑制全面优于掩码，参考解无一致优势。
- **2612.49553** When to Resize, When to Prune? Training-Free Visual Token Compression via Rate-Distortion Routing and On-Manifold Selection：针对"resize 悖论"（同预算下 resize 常胜 pruner，但图表/超高分辨率搜索上失效），ReSnap 用 RD-Router 在跨尺度 resize 失真与空间校准有效秩间权衡、把每张图路由到纯 resize/预缩放/全分辨率剪枝之一，ManifoldSnap 用 Voronoi-medoid 量化把前景权重吸附到完整 token；Qwen3.5-9B 与 Qwen3-VL-4B 全基准每个预算点都胜过 resize 与既有方法，并加速 4K serving、
- **2612.48193** Prune in Token Space, Recover in Logit Space: Residual Visual Compression for Efficient Diffusion VLMs：ReVC 利用并行掩码扩散"第一步全分辨率预测全部答案位置 logits"的性质，保持 Step 1 不压缩，把压缩解码表述为残差 logit 估计：一次压缩参考前向测得 Step 1 logit 残差并跨步复用；理论上残差复用消去参考偏置、分离视觉-上下文交互漂移（支配 KL 与竞争者间隔）；四个 dVLM 九个基准上比 RedVTP 相对精度 +17.7%（90% 名义压缩），2.71× 加速下保留 97.5% 全分辨率精度。
- **2612.50011** Blind Drift: Visual Token Compression Pushes Video-LLMs Toward Answering Without Seeing：论文定义 Blind Drift：压缩使模型预测与表征向"不看视频的 Blind 基线"靠拢，准确率因得失相抵而虚高；提出 V-Sense（用全模型答案对 per-token 注意力偏置的梯度蒸馏出的轻量问题感知选择器）在压缩前保留重要视觉 token；并构建 MustSee 基准（只保留必须看视频才能答对的问题）；Qwen2.5-VL-7B 与 LLaVA-Video-7B 上 V-Sense 同预算 SOTA，MustSee 上超最强前法 4% 以上。
- **2612.47583** ClipForest: Exploiting Anatomical Continuity for Visual Token Compression in 3D Medical Images：ClipForest 免训练、模型无关：编码前把体积分成 clip 并合并高相似切片（无学习参数），编码后每 clip 建森林——解剖连续性树抓跨切片重复结构、局部体积树抓 clip 内后期出现的显著区；Lingshu-7B + DeepTumorVQA 上 5% token 保持 103.5% 原始精度、TTFT −48.0%，三个医学 VLM × 三个 3D CT 基准在 5%/10%/20% 保持率下 SOTA 精度-延迟权衡。
- **2612.48955** ResAR: Efficient Residual-Centric Inference for Spacetime Autoregressive Video Generation：ResAR 观察：被省略注意力替换为廉价池化修正后，相关量不再是原始注意力重要性或张量重建误差，而是近似注意力算子未解释的输出残差；据此提出残差中心框架——Output-Sensitive Routing（按后修正残差风险分配 token 级注意力）+ Residual-Interaction Quantization（保留池化统计、低比特历史拟合残差 K-V 交互）；InfinityStar 上 OSR 1.86× 端到端（720p/5s），叠加 FFN FP8 达 2.0
- **2612.48432** PhysCache: Training-Free Physics-Aware KV Cache Compression for Spatiotemporal Forecasting：PhysCache 免训练地把物理归纳偏置引入推理时内存管理：综合时间变率、空间梯度、控制方程残差与注意力相关性，在预算内选择性保留物理信息性 token；不改参数、不训架构，直接作用于预训练因果时空 Transformer，建立多物理系统上精度-效率权衡、长程预测、物理一致性与可扩展性的评测框架。
- **2612.50393** Share the Cache, Rewrite the State: Early-Exit Prefill for Hybrid Linear-Attention LLMs：HyBridge 让 full-attention 层共享 KV cache、线性注意力层独立重写自己的状态，prefill 在中间层提前退出、KV cache 减半；SGLang 实现 1M 上下文 1.95× prefill 加速、在线吞吐 1.83×；1B–9B 四规模语言建模损失一致低于 iso-compute 基线，并扩展到 32B。
- **2612.48839** InvariKV: A Fast, Bit-Reproducible Inference System for Long Reasoning Chains：InvariKV 以"缓存状态只依赖已提交 token"为设计约束，协同设计 4-bit 逐出式 KV 缓存、多位置 kernel 与调度，证明投机解码在该约束下精确，六个模型 64K token 内跨负载/步长/抢占 bit 级一致，4B 模型上比自家 FP8 引擎快 1.59–1.68 倍。
- **2612.50290** From Adjacency to Similarity: Mitigating Periodic Weak Spots in Compressed Sparse Attention Indexers：论文提出信号稀释假设并推导组内 logit 方差与稀释的双边理论界，据此设计 Spark-Regroup——按 query 感知相似度（嵌套时间+特征空间二分）而非位置相邻分组，256K NIAH 上把连续分块 28.71 个百分点的 best-to-worst 相位差压缩到 0.78。
- **2612.47797** BrowSA: Semantic Aware Sparse Attention for Web Agents with KV cache packing：BrowSA 利用 HTML 等结构化格式自带的语义边界定义 chunk，用适配不等长 chunk 的校准分数进行筛选，并把选中 chunk 打包进物理 KV 页（选什么就取什么），decode 注意力延迟最多降 68% 且在 WebVoyager、GAIA、Online-Mind2Web 上成功率持平或更高。
- **2612.49771** Timetable: Serving LLM Agents with Efficiency Contexts：Timetable 提出 efficiency context（eCtx）抽象：一个对未修改 Agent 不可见的影子上下文，原地复用会话上下文、附加历史观测动作时长作为环境反馈，让模型自己推导动作持续时间来指导缓存保留/逐出决策，替代按最近性逐出或按动作类型硬编码钉住整会话的做法。
- **2612.49335** Assayer: Aggressive Compilation, Conservative Release for Tool-Using LLM Agents on Edge Devices：Assayer 是跨 6 层的 Agent 编译器，构建产物必须通过统计发布门（任务成功非劣效检验、禁止写入零容受护栏、设备预算、溯源审计）才能发布；在 Apple M4 Pro 上 10 次预注册 held-out 门运行（8,980 episodes）中，MoE 3B active 计划工作流构建以 0.21 倍延迟达 99.7% 成功率（对照完整推理 4B 的 81.0%），0.8B 蒸馏学生 100% 且 0.10 倍延迟。
- **2612.48768** Simeron Recall pairs dual-plane retrieval with encrypted and one-bit memory：Simeron Recall 以 Haar 旋转球面码、键控词汇 Bloom filter 和冻结模型重排序为固定前端，搭配可互换的两种后端——认证压缩 vault 与相位锁定二值权重库；在 Bussgang 符号量化的线性权重叠加框架下，更宽的二值权重库在每个固定字节预算上都胜过高精度库，两种后端在 SQuAD、Wikipedia、6 个 BEIR 基准、长上下文检索与百万事实存储上暴露出清晰的存储性能边界。
- **2612.47674** Elastic Unified-Memory Co-Packing: Bidirectional KV-Sandbox Slab Swapping and Lifecycle-Aware Admission for Local AI Agent Fleets：前作 CoPack-Agents v0.0.1 的固定 KV/沙箱边界使 N=96 时 KV 命中率从 70.1% 跌到 28.7% 而沙箱 RAM 闲置；CoPack v0.0.2 用 mmap/munmap 弹性 KV slab（shrink-before-grow 守恒、DRAM 双向流动）、退出 Agent 的 KV 主动回收 + 无锁 slab 压缩 + write-on-evict 磁盘溢出、分层驱逐（Tier-1 low_queue / Tier-2 auto_
- **2612.48999** Reprise: Adapting Post-Trained Reasoning Language Models for Looping：Reprise 是首个将后训练推理模型改造为循环模型、并在难推理任务上超过原模型的工作：通过 Loop Residual Injection 架构机制启用循环，再用 Initial-policy Distillation 在模型自身推理轨迹上蒸馏适配，Qwen3-0.6B 平均提升 10.5 分、Qwen3-1.7B 提升 5.0 分。
- **2612.48144** Unified video compression for human and machine vision：该框架让视频理解与重建共享同一组空间锚点：适配的 VLM 直接从压缩特征答题（不重建图像），单步扩散模型用同一批锚点加帧间紧凑变化表示完成重建；4 个视频问答基准上精度与原始模型在未压缩帧上的差距在 1 个百分点以内，3 个重建数据集上在 LPIPS-Alex 匹配感知质量时比特率较 HEVC 降低 97.2–98.6%。
- **2612.47693** ByteHand: How Many Bytes Do We Need for 2D Hand Pose Estimation?：ByteHand 从单张 64×64 RGB 手部图像预测 21 个关节点，通过圆形相关让同一外观滤波器跨旋转/反射复用、单指独立打分并在局部骨骼坐标中细化关节位置；FreiHAND 上 PCK@0.1 达 33.07%（1,017 字节）与 55.44%（16,374 字节）。
- **2612.48925** Learning What to Keep: Online Semantic Retention for Long-Horizon LLM Contexts：SAVOR（Slate-Aware Valuation for Online Retention）对 B+1 个潜在移除联合打分；对话轨迹结束后用一步后见之明评判每次移除后剩余记忆还能支撑多少未来任务，产生成对监督且保持推理因果性；在 LoCoMo、PersonaMem-v2、PerLTQA 上分别弥合 random-to-oracle 差距的 37.8%、39.3%、59.4%，超过最佳启发式 19.3/1.6/23.2 分、超过最佳 Gemini rater 14.1/2
- **2612.50232** Cache Complete Cone Prefill for Local-Attention Decoders：C3P 从请求的 logits 与后续解码读取的缓存状态反向追踪依赖，只执行"完全锥形"内的计算；证明其在实数算术下精确复现两者且在只删原始操作的调度中最小，并给出每层需处理位置数的闭式表达；A100 上 BF16 Mistral-7B prefill 延迟较已做 final-layer slicing 的 FlashAttention-2 基线最多降 10.6%，且在 vLLM 内与 MoE 混合模型上同样有效、随 prompt 变长收益增大。
- **2612.50343** Decoupling Time and State: Non-Autonomous Semi-Linear Caching for Diffusion and Flow Transformers：SemiLinearCache 把反向采样视作非自治 ODE，先用中心 ridge 外移去开环趋势（BF16 常数锚点精确复现），再用递归 rank-1 Good Broyden 更新只修正闭环 innovation，并用 ridge 投影保持率 κ² 门控；FLUX.1-dev 上每次跳过仅增 1.25 ms、零额外峰值 VRAM，一个冻结预测器跨 5 个骨干在 SD3.5-Large 上达 1.49 倍等质加速、18/18 BD 指标全胜。
- **2612.50550** A 60.6 mW 0.386 mm^2 Automatic Speech Recognition Accelerator with K/V Local Token Merging and Phase-Aware Scheduling：算法侧 KV-LTM 只在 K/V 投影输入上做 16-token 局部窗 token 合并（Q 投影输入保留以保证精度）；硬件侧相位感知调度让两个矩阵乘引擎在 KV-LTM 阶段并行、其余阶段流水，配合权重共享的空间复用；16 nm 实现 60.6 mW、0.386 mm²、1 GHz，性能损失可忽略。
- **2612.49216** SLMCoach: Context-Adaptive LM-Head Caching with Cross-Turn Reuse for Efficient Small Language Model Inference：SLMCoach 形式化跨轮 LM-head 缓存问题，利用对话上下文连续性选择性保留高复用潜力的 LM-head 行并预算约束下增量更新缓存；多轮对话基准上 LM-head 足迹降 99.2%、峰值 GPU 显存降 51.5%，响应保真度与全 head 相当。
- **2612.48709** Cache Once, Adapt Loops in Looped Diffusion Language Models：COAL 免训练地跨步携带循环状态、每层只留一份缓存，并只在状态未收敛（按状态变化量或新提交 token 的 surprisal 判断）时增加循环；对从自回归模型转换来的模型改缓存前两个循环；3 个属性的短 probe 即可配置新模型，Basil/ALoDLM 数学推理与代码生成池化准确率变化仅 -0.9~+0.5 分。
- **2612.48623** CacheUp: Incremental Cache Transfer When Hybrid Language Models Take Turns：CacheUp 让返回模型直接用对方的激活更新缓存而免完整前向：Gated DeltaNet 层用自己的递归在"翻译后的输入"上推进状态，全注意力层发现常用线性映射迁移 K/V 会压缩 key 范数、把注意力从迁移 token 上移开，遂按头恢复 key 范数并在长重复段锐化注意力；3 对 Qwen3.5、3 组任务上平均仅落后 incremental prefill 1.44 分而超过所有缓存迁移基线，大模型接管小模型时在 32K 历史、缺 4K/16K token 场景 
- **2612.50670** Smaller Classifiers, Same Decisions: When Does Compression Save Work?：论文比较"带误差界的压缩副本回查"、"逐位读精确权重直到确定"、"跳零输入精确计算"三种方法在 1,797 张数字图、1,280 个构造请求、998 条社交媒体评论上：4-bit 权重时 48% 的数字决策仍需精确权重且每张图至少一个决策如此；只回查不确定分类器少读 13% 权重数据、全量回查反而多读 38%；两台虚拟服务器上跳零 + 32-bit 权重是最快精确方法。
- **2612.48556** Binary Attention: Towards Computationally Efficient Large Language Models：Binary Attention 受二分搜索启发，token 不再与全序列计算注意力分数，而是迭代式地收窄搜索空间、做选择性上下文评估，目标是逐步消除不必要的 token 交互并在保持甚至提升性能的同时降低自注意力的时空复杂度。
- **2612.47859** Red-Teaming Reasoning Monitors by Compressing Hidden Scratchpads：Scratchpad Compression 是一种 RL 式诱发方法，通过压缩模型的隐藏推理 scratchpad 显著提高成功逃逸分数，为推理监控器提供更强红队压力测试。
- **2612.48325** ProCal-Omni: Zero-Eviction Calibration for Duration-Driven Modality Starvation in Audio-Visual LLMs：ProCal-Omni 是锚定音视 token 平价的零调优、单遍、零 KV 驱逐控制器：早层用 Prefix-Split 注意力做全局少数派 logit 校准，融合 Triton 解码 + 纯 CPU 等预算帧重分配；三种骨干（Dense/Hybrid/Sparse MoE）四个基准上双向增益、平衡负载中性、prefix KV bit 级不变、GPU prefill 开销 <1.1%、30 分钟融合解码差距控制在 2.0% 内。
- **2612.48986** Letting LLMs' Own Predictions Guide Context Compression through Attention Write Projections：WriteAlign 把每个 attention write 投影到最可能 next token 的 log-prob 对 LM-head 输入的梯度方向上，因正负号投影都可能承载证据而对头、层求绝对值和以避免抵消；每个窗口只需一次 prefill、无反向传播无解码；1,500-token 预算下 LongBench 三个 reader 中两个排名第一，Qwen2.5-7B-Instruct 在 4K–32K 输入上平均端到端 TTFT 降 15%，得分 37.23 对全文上
- **2612.49230** TokenDSP: Training-Free Prompt Compression via Spectral Residual and Information-Theoretic Analysis of Token Embeddings：TokenDSP 把小冻结编码器的上下文嵌入轨迹当作多通道离散时间信号，用短时傅里叶变换变体恢复局部重要词，另评线性预测编码 innovation 与高斯过程条件方差两种免训练备选，加保护数字/否定/专名的规则覆盖层；与 gpt-4o-mini 端到端（SQuAD/GSM8K/HotpotQA 各 500 例）在共同 60% 保留轴上，三任务均与监督基线统计不可区分（SQuAD 93.2 vs 93.6、GSM8K 82.8 vs 83.6）。
- **2612.50036** Routing by Block Summaries Can Miss High-Scoring Keys in Compressed Sparse Attention：论文隔离该效应：固定摘要网格原点、改变路由网格会改 24.46% 自然文档的最终预测；提出 Axis16——在 16 个 query 选定坐标上给保留 key 打分、32 候选重排 16 条注意力链接；3 个固定 Qwen3-0.6B、512 条 8K 检索例上 worst-phase 准确率 98.57%（原块路由 95.51%、全准入控制 93.62%），边界修复后 +4.95 个百分点。
- **2612.50540** BB-GRPO: An Uncentered Brevity Bonus for Chain-of-Thought Compression：BB-GRPO 给正确轨迹（即使组内有错误轨迹）加非负、非居中的 brevity bonus，大小与"比组内最长正确轨迹短多少"成比例，单一系数加权；bonus 与 policy loss 只在推理 token 上计算；Qwen3.5-4B + LoRA、8,192-token 预算下 MATH-500 从 50.0% 升至 91.6–93.2%，中位推理长度 7,475 降到 508–534 token，比 DDCA 规则短 2.7 倍且准确率高 2.6–4.2 分。
- **2612.50965** Tangra: Adaptive Bidirectional Activation Compression for Attention-FFN Disaggregated MoE Serving：Tangra 的 Riptide 双向边界编解码器（前向/返回独立配置精度、Hadamard 旋转逆变换折叠进 FFN 输入权重、精度切换零开销）+ 步分桶在线速率控制器，固定精度下中位 TPOT 比 BF16 最多降 2.2 倍、输出吞吐最多升 2.03 倍；在 DS-MoE-16B 生产对话 trace 上，控制器以固定 6-bit 延迟的 4% 之内把标定质量成本降低 7.8 倍。
- **2612.50850** The Gauge of Low-Precision Fast Matrix Multiplication：在舍入误差模型下证明该误差随行大小失配增长且被全矩阵平均误差掩盖；解法是先逐行归一化再混合、事后恢复尺度（不改变精确乘积），再离线校准每层的块混合系数；8 个 6B–14B 模型上把长上下文 FP8 相对 BF16 的 KL 散度比基线快矩阵乘法降低约 35%（34.81%），H20 上 FP8 预填充延迟再降约 5%，且 gauge 无需重拟合即可迁移到 MXFP8/NVFP4。
- **2612.51084** Understanding the Principles and Techniques of Efficient LLM Inference：论文建立"切换阈值"理论：当 prompt 长度落在特定区间时 prefill 用 GPU、decode 切 CPU 可降低端到端延迟，给出预测误差额外延迟界与 ±5% 吞吐不确定性下的最坏阈值；应用到已发表的 20 个模型-设备配置，19 个名义下阈值为止、16 个在 ±5% 变化下仍为正。
- **2612.51096** Scaffolding Compression, Not Latent Composition: Controlled GRPO Token Squeezing on a Variable-Loop Transformer：在 TML 26.4B MoE 12 循环层模型上用程序生成的 d-hop 指针追踪做受控 GRPO：预算挤压的 L=3（R2）比同样挤压的 L=1（R1）token 少 30–37%（d=12 时 93.9 vs 148.5）且 320-token 上限下保持 95.8–100% 准确率，但双层逐循环线性探针显示模型学到的是"脚手架压缩"（更省 token 的文本推理模板）而非把计算移入隐空间组合。
- **2612.50992** OmniPlex-RL: Context Compaction for Native Omni-Modal Agentic Reinforcement Learning：OmniPlex-RL 在上下文填满前以 segment 形式压缩、把每条观测连同重开原始媒体的调用存入全模态超图记忆、每 segment 独立作为样本并以分模态移动批基线训练；12 个文本/多模态/全模态基准（5 个 held out）全部领先，平均 F1 27.0，超过 8 个基线中最强者 4.5 分。
- **2612.51042** Peacodec: Automatic Compressor Discovery with AI：Peacodec 用 Multi-Session Recursive Self-Improvement（MS-RSI）工作流积累知识且不膨胀输入上下文；9 个数据集、5 种规格、4 个 agent 的评测中，每次约 3 小时、成本约 10 美元的运行所产压缩器在每个任务上都超过最强基线：传感数据 NMSE 降低 6.5–27.9 dB、科学数据比特率降低 13.5–75.8%，并超过 JPEG XL 与 Opus 等专家设计媒体编解码器。

## 五、评分依据

### 量化（深度精读，22 篇）

- **2612.47642** NeoNTT: Unifying Spatial and NTT-Based Convolution for Quantized CNNs（8/8/8/5）：FPGA 上 NTT 与打包 INT8 空间卷积共享 DSP 阵列，15 个 CNN 17 种配置混合域 1.29× 几何加速、回读逐字节一致；复现 NTT 变换逐位一致+值域检查触发。硬件工作复现门槛高故复现分 5。
- **2612.48743** GGUFlash: An Inference Engine for Fast, Lossless Speculative Decoding of Quantized GGUF LLMs（8/7/8/6）：GGUF 量化 LLM 无损投机解码引擎；复现 row-invariant fp32 层 51/64 元素顺序敏感、bf16 一致、tape-fold 回滚一致，验证其无损核心论点。
- **2612.49790** What Does a Compressed AI Safeguard Miss? Counting the Detections Lost After Quantization（7/5/8/6）：首个量化后护栏检出损失的计数审计；创新性高但压缩维度非主打故压缩分 5；复现总量掩盖与逐条损失方向。
- **2612.50003** OARS-KV: Output-Aware Ranking with Query-Aware Static Allocation for Mixed-Precision KV Cache Quantization（8/8/8/6）：输出感知排序+查询感知静态分配的混合精度 KV cache；复现 ERS 恢复率 90.9% vs 随机 11.8%。
- **2612.50015** Does Calibration Data Matter for Static Key-Channel Selection in Mixed-Precision KV Cache Quantization?（7/6/7/7）：系统回答校准数据对静态 key 通道选择是否重要；复现跨域共享核心通道、随机通道损失 13×，结论稳健。
- **2612.48034** WaveFit: Wave-Aware Split Selection for INT4 KV-Cache Decode Attention（8/8/7/6）：波感知 INT4 KV 分裂选择；论文为解析模型，README 已注明 7-8× 解析收益不可与其 2.87× 直接比较，证据边界诚实。
- **2612.49620** ReCast: Compressing Recurrent Checkpoints with Three Inputs（7/7/8/5）：三输入循环 checkpoint 压缩 ReCast；复现总变分 0.0459 vs 4-bit 0.3926，压缩-保真权衡方向一致。
- **2612.47407** Neither Prefixes nor Expansions: Learning and Mixing Sparse Representations of Text Embeddings（7/7/8/6）：学习并混合文本嵌入稀疏表示，SE 0.647 vs prefix 0.347、MORSE 提升跨域；复现方向一致。
- **2612.48059** The Precision Trap in Continual Low-Precision Adaptation（7/6/8/6）：揭示持续低精度适配的奇异向量泄漏机制；复现 RN/SR 泄漏 5.4e-2/39.9 vs 低秩银行 1.7e-6，机制清晰。
- **2612.50566** Low-Power GELU-Induced Dynamic Precision for Feed-Forward Networks in Transformers（7/7/8/5）：GELU 诱导的动态精度降低 FFN 功耗；复现 EAZ 内衰减比 0.034 vs 外 0.941，验证了误差局部性假设。
- **2612.48228** Not Every Loop Needs Every Bit: Adaptive Low-Bit Reuse for Looped Language Models（7/7/8/6）：循环 LLM 自适应低位复用 EchoQuant；复现恒等式 0.30802≈0.30802、复用误差 1.43 vs 无修正 32.4。
- **2612.49014** Three Bits Are Enough: Training-Free Transform Coding of the Key-Value Cache（8/8/8/5）：免训练 3-bit KV 变换编码；复现 FaP 改善 68.1%。
- **2612.50180** AQSpike: Efficient FPGA Hardware Generation for Spiking Neural Networks（7/7/8/5）：SNN FPGA 整数流水线 AQSpike；复现整数路径 vs 量化浮点参考 100% 逐位一致、4b 脉冲差异 3.03%，硬件生成部分门槛高。
- **2612.48579** MambaMolt: Low-Rank Recurrent State Truncation with Iterative SVD Update for Memory-Efficient Hybrid Mamba Inference（8/8/8/6）：Mamba 低秩循环状态截断+迭代 SVD 更新；复现 RWT 读出误差 9.9% vs 纯截断 29.1%。
- **2612.50328** EntroMCU: A Hardware-Algorithm Vision for LLM Inference on Microcontrollers（8/9/8/4）：MCU 上 LLM 推理的硬件-算法愿景，熵编码 1.05-1.65 bit/权重复现；愿景宏大但工程门槛极高。
- **2612.50297** Rounding Errors and Bit Allocation in Mamba Language Models（7/7/7/6）：Mamba 舍入误差与位分配的系统分析；复现旋转后 row 分组占优、gate/value 恢复收益，结论为经验规律。
- **2612.47238** Precision-Aware Training of Binary-Weight Classifiers on Coupled-Oscillator Ising Chips（8/8/9/3）：耦合振荡 Ising 芯片上二值权重分类器的精度感知训练；复现 RN 塌缩 62%、SR 集成 0.900>单 SR 0.846>RN 0.720；芯片不可得故复现分 3。
- **2612.47715** Quantisation Preserves Accuracy, Not Resistance to Pressure: A Four-Check Audit of Quantised Language Models（6/5/8/7）：四查审计：量化保精度不保抗压力；复现 sway 漂移方向；属审计/测量类，压缩倍率非主打。
- **2612.50342** MXFP4-BP211: Zero-Overhead Progressive Bit-Plane Decomposition for Per-Request Precision Scaling on Unified-Memory Blackwell MoEs（8/8/8/5）：MXFP4 零开销位平面分解支持 Blackwell MoE 每请求精度伸缩；复现 4-bit 0-ULP 恢复、balanced 改善 5.4%（论文 7.3%）。
- **2612.50598** Serving π0.5 on One Intel Arc Pro B70: Accuracy, Latency and Moving Scenes（8/8/7/5）：在单张 Intel Arc Pro B70 上服务 π0.5 VLA，FoldQuant 误差折叠；复现 FoldQuant 误差降 95%、分解恒等精确。
- **2612.50965** Tangra: Adaptive Bidirectional Activation Compression for Attention-FFN Disaggregated MoE Serving（8/8/9/4）：MoE 服务双向激活压缩 Tangra：中位 TPOT 最多降 2.2×、吞吐最多升 2.03×；复现 Hadamard 折叠恒等 RMS 完全相等；系统复杂度高故复现分 4。
- **2612.50850** The Gauge of Low-Precision Fast Matrix Multiplication（7/6/8/6）：低精度快速矩阵乘的 gauge 自由度分析；复现小元素误差 gauge 降 33%，并注明 per-row-scale FP8 缩放在论文 §4 亦不变。

### 剪枝（基础分析，2 篇）

- **2612.48467** SphereRoute-Nano: Deploying a 63.5 MiB CPU-Native Hypersphere Router for Edge Routing and Local Wiki Retrieval（7/9/7/5）：SphereRoute-Nano 用词表剪枝的 multilingual-e5-small（保留 100,213 token，tokenizer RSS −73.8%、冷启动 3.47×）+ 五个 Q8_0 ProtoMoE 残差头 + 余弦 MenuFamiliarityGate，在 24,245
- **2612.50731** PURGE: Extreme MoE Pruning via Joint Reconstruction with Functional Token Weighting（8/8/8/5）：PURGE 对每层解一个流式二次代理的凸松弛（单次/成对删除精确、每 token 仅需两次额外专家评估），再用原生重路由下的贪心交换精炼，并以功能 token 加权（推理 token 与答案 token 不同权重、强调推理转折位置）平衡重构；极端剪枝下无重训练即超基线。

### 蒸馏（基础分析，13 篇）

- **2612.47585** Recovering Pruned MoEs by Adapting Expert Outputs（7/7/7/5）：用 next-token 知识蒸馏学习每保留专家一个通道尺度或 rank-one 修正并合并进权重；两者在所有配对运行中都优于路由器蒸馏，OLMoE 上 Rank-one KD 比 Router KD 在 held-out GSM8K 高 20.9 个百分点。
- **2612.47972** Learning from Reflection: On-Policy Self-Distillation for Text-to-Image Generation（8/7/8/5）：T2I-OPSD 让当前模型兼任学生与自教师（自教师额外条件于学生生成图 + 文字反思），在共享的学生诱导状态上对齐速度预测，把图像级反馈变成稠密方向监督；配合参考中心残差蒸馏稳定训练，组合生成基准上取得领先且无额外采样步/推理内存。
- **2612.47028** Towards Efficient Consistency Models via Variance-Reduced Distillation（8/7/8/5）：vrCL 用学生引导的样本对（student-guided sample pair）保证训练稳定，同时把教师评估从训练中消除，计算成本与训练时间大幅下降，100k 迭代即取得有竞争力的生成质量。
- **2612.49851** Fiber-wise Wasserstein Gradient Flow Distillation for One-step Generation with Concept Unlearning（8/7/9/4）：DaF-Flow 把单步学生与多步教师的类条件分布对齐表述为纤维化的 Wasserstein 梯度流，每类独立传输；蒸馏通过把学生生成分布逐步输运到教师分布实现，概念遗忘通过把目标类分布重定向到参考类分布实现——同一框架内同时完成，无需额外的可训练 score/velocity 网络。
- **2612.49813** Tikhonov Adapters: Backpropagation-Free Adaptation of Large Language Models via Self-Distillation（7/7/8/6）：Tikhonov 适配器是逐层轻量残差分支，仅由前向 pass 的隐层差分闭式解出；内存接近推理水平，上下文内化任务上比梯度基线快、峰值内存降 63% 且在多数基准更优；投机解码中其草稿器比 training-free 探针强、比梯度训练省 3.4× 内存与 5.6× 时间。
- **2612.47627** PA-Tree: Sparse CDF Distillation for Sampling-Aware Speculative Decoding（8/7/8/5）：PA-Tree 蒸馏目标模型的 CDF（累计分布函数）到 16 个候选 token + 17 个间隙的稀疏结构上，推理时按目标随机抽样落在预测区间的位置给分支打分，动态规划分配 7 个验证节点；Qwen3.8-27B 九数据集 3,030 请求上，比 DSpine/DFlash2 原生链每轮提交 t
- **2612.47858** ADAPTIVE: Geometry-Aware Compression for Offline Distillation（7/8/7/5）：ADAPTIVE 用学生 token 向量确定压缩引起的梯度误差，导出 checkpoint 间训练损失差异的尖锐界，据此选择保留哪些 token、如何在位置间分配存储；Qwen2.5-1.5B 上 12 字节/位置把预测散度比最强稀疏基线（Renormalized Top-4）降 77%，Pyth
- **2612.49651** How Much of the Teacher Survives? Student Capacity and Transfer Data in Distilling Anti-Spoofing Capability from XLS-R（7/6/7/6）：冻结 XLS-R 1B 教师做任务无关表征蒸馏，固定教师监督预算下比较五种规模学生与 50–978 小时独立语音；学生容量主导：47M→315M 参数把对教师的 EER 差距从 4.6 缩到 2.1 个百分点，而 20 倍数据只改变至多 1.2 点；残差差距基准相关，315M 在 ASVspoof 
- **2612.47240** Dory2.0 4B: A Looped Language Model That Teaches Itself（8/7/8/4）：Dory2.0 4B 混合 Gated DeltaProduct 与注意力、共享 recurrent 块每 token 应用 1–4 次，用自适应 delta 更新与 loop conditioning 支持单 checkpoint 多计算预算；深度蒸馏后每个 loop 数平均提升（1 loop 收
- **2612.47734** How Much Speedup Is Left for Speculative Decoding on MoE Models?（7/6/7/6）：对 6 个 MoE 与 4 个密集目标比较"草稿免费且全接受"的理想加速与真实草稿实现：理想下 MoE 达线性加速限的 50%（每 token 自选专家）/60%（同专家），密集目标 70–78%；真实草稿验证翻倍约多 1 个输出 token，但 MoE 实现加速掉 10%、密集 27B 涨 7%；
- **2612.49951** DChord: Schema-Aware Speculative Decoding for Structured Generation（8/7/8/5）：DChord 的 PairDraft 只预测字段值与结束标记（由解码状态编码器按当前解码位置条件化），pair 状态机在预测边界注入 schema 决定结构；PairCut 在并发服务中把结构 token 视为确定，验证决策只针对值；Qwen3.5-4B/Qwen3.6-35B-A3B/Gemma4
- **2612.49677** Overthinking Contagion Collapse: Finite-Budget Thinking-Mode Distillation Failure and Zero-Teacher RL Recovery（6/6/8/4）：在 Qwen3 0.6B–8B 上审计 <12% epoch、1k–4k token、严格 think 标签的 on-policy 蒸馏，发现 Overthinking Contagion Collapse：token 级 Exact-RKL 把 0.6B 的 MATH-500@2048 打掉 18
- **2612.50068** Turning Disagreement Into Supervision: Clipped-Token Suppression in On-Policy Self-Distillation（7/6/8/5）：逐点裁剪（pointwise clipping）把师生分歧转化为监督：分解为被裁 token 的抑制 + 剩余 token 的偏好匹配；在 Shortest Path 中性文本上，只恢复抑制一项即把 Qwen3-4B-Instruct-2507 准确率 +8.4 个百分点（偏好匹配只 +0.5）；学

### 其他（基础分析，36 篇）

- **2612.49553** When to Resize, When to Prune? Training-Free Visual Token Compression via Rate-Distortion Routing and On-Manifold Selection（8/8/8/6）：针对"resize 悖论"（同预算下 resize 常胜 pruner，但图表/超高分辨率搜索上失效），ReSnap 用 RD-Router 在跨尺度 resize 失真与空间校准有效秩间权衡、把每张图路由到纯 resize/预缩放/全分辨率剪枝之一，ManifoldSnap 用 Voronoi-m
- **2612.48193** Prune in Token Space, Recover in Logit Space: Residual Visual Compression for Efficient Diffusion VLMs（8/8/8/5）：ReVC 利用并行掩码扩散"第一步全分辨率预测全部答案位置 logits"的性质，保持 Step 1 不压缩，把压缩解码表述为残差 logit 估计：一次压缩参考前向测得 Step 1 logit 残差并跨步复用；理论上残差复用消去参考偏置、分离视觉-上下文交互漂移（支配 KL 与竞争者间隔）；四个
- **2612.50011** Blind Drift: Visual Token Compression Pushes Video-LLMs Toward Answering Without Seeing（7/6/8/6）：论文定义 Blind Drift：压缩使模型预测与表征向"不看视频的 Blind 基线"靠拢，准确率因得失相抵而虚高；提出 V-Sense（用全模型答案对 per-token 注意力偏置的梯度蒸馏出的轻量问题感知选择器）在压缩前保留重要视觉 token；并构建 MustSee 基准（只保留必须看视频
- **2612.47583** ClipForest: Exploiting Anatomical Continuity for Visual Token Compression in 3D Medical Images（8/8/7/5）：ClipForest 免训练、模型无关：编码前把体积分成 clip 并合并高相似切片（无学习参数），编码后每 clip 建森林——解剖连续性树抓跨切片重复结构、局部体积树抓 clip 内后期出现的显著区；Lingshu-7B + DeepTumorVQA 上 5% token 保持 103.5% 原
- **2612.48955** ResAR: Efficient Residual-Centric Inference for Spacetime Autoregressive Video Generation（8/8/8/5）：ResAR 观察：被省略注意力替换为廉价池化修正后，相关量不再是原始注意力重要性或张量重建误差，而是近似注意力算子未解释的输出残差；据此提出残差中心框架——Output-Sensitive Routing（按后修正残差风险分配 token 级注意力）+ Residual-Interaction Qu
- **2612.48432** PhysCache: Training-Free Physics-Aware KV Cache Compression for Spatiotemporal Forecasting（8/8/7/6）：PhysCache 免训练地把物理归纳偏置引入推理时内存管理：综合时间变率、空间梯度、控制方程残差与注意力相关性，在预算内选择性保留物理信息性 token；不改参数、不训架构，直接作用于预训练因果时空 Transformer，建立多物理系统上精度-效率权衡、长程预测、物理一致性与可扩展性的评测框架。
- **2612.50393** Share the Cache, Rewrite the State: Early-Exit Prefill for Hybrid Linear-Attention LLMs（8/8/8/5）：HyBridge 让 full-attention 层共享 KV cache、线性注意力层独立重写自己的状态，prefill 在中间层提前退出、KV cache 减半；SGLang 实现 1M 上下文 1.95× prefill 加速、在线吞吐 1.83×；1B–9B 四规模语言建模损失一致低于 i
- **2612.48839** InvariKV: A Fast, Bit-Reproducible Inference System for Long Reasoning Chains（8/7/8/5）：InvariKV 以"缓存状态只依赖已提交 token"为设计约束，协同设计 4-bit 逐出式 KV 缓存、多位置 kernel 与调度，证明投机解码在该约束下精确，六个模型 64K token 内跨负载/步长/抢占 bit 级一致，4B 模型上比自家 FP8 引擎快 1.59–1.68 倍。
- **2612.50290** From Adjacency to Similarity: Mitigating Periodic Weak Spots in Compressed Sparse Attention Indexers（7/7/7/6）：论文提出信号稀释假设并推导组内 logit 方差与稀释的双边理论界，据此设计 Spark-Regroup——按 query 感知相似度（嵌套时间+特征空间二分）而非位置相邻分组，256K NIAH 上把连续分块 28.71 个百分点的 best-to-worst 相位差压缩到 0.78。
- **2612.47797** BrowSA: Semantic Aware Sparse Attention for Web Agents with KV cache packing（7/8/7/6）：BrowSA 利用 HTML 等结构化格式自带的语义边界定义 chunk，用适配不等长 chunk 的校准分数进行筛选，并把选中 chunk 打包进物理 KV 页（选什么就取什么），decode 注意力延迟最多降 68% 且在 WebVoyager、GAIA、Online-Mind2Web 上成功率
- **2612.49771** Timetable: Serving LLM Agents with Efficiency Contexts（8/8/8/5）：Timetable 提出 efficiency context（eCtx）抽象：一个对未修改 Agent 不可见的影子上下文，原地复用会话上下文、附加历史观测动作时长作为环境反馈，让模型自己推导动作持续时间来指导缓存保留/逐出决策，替代按最近性逐出或按动作类型硬编码钉住整会话的做法。
- **2612.49335** Assayer: Aggressive Compilation, Conservative Release for Tool-Using LLM Agents on Edge Devices（8/8/8/4）：Assayer 是跨 6 层的 Agent 编译器，构建产物必须通过统计发布门（任务成功非劣效检验、禁止写入零容受护栏、设备预算、溯源审计）才能发布；在 Apple M4 Pro 上 10 次预注册 held-out 门运行（8,980 episodes）中，MoE 3B active 计划工作流构
- **2612.48768** Simeron Recall pairs dual-plane retrieval with encrypted and one-bit memory（7/8/7/3）：Simeron Recall 以 Haar 旋转球面码、键控词汇 Bloom filter 和冻结模型重排序为固定前端，搭配可互换的两种后端——认证压缩 vault 与相位锁定二值权重库；在 Bussgang 符号量化的线性权重叠加框架下，更宽的二值权重库在每个固定字节预算上都胜过高精度库，两种后端
- **2612.47674** Elastic Unified-Memory Co-Packing: Bidirectional KV-Sandbox Slab Swapping and Lifecycle-Aware Admission for Local AI Agent Fleets（8/8/8/4）：前作 CoPack-Agents v0.0.1 的固定 KV/沙箱边界使 N=96 时 KV 命中率从 70.1% 跌到 28.7% 而沙箱 RAM 闲置；CoPack v0.0.2 用 mmap/munmap 弹性 KV slab（shrink-before-grow 守恒、DRAM 双向流动）、
- **2612.48999** Reprise: Adapting Post-Trained Reasoning Language Models for Looping（7/7/8/5）：Reprise 是首个将后训练推理模型改造为循环模型、并在难推理任务上超过原模型的工作：通过 Loop Residual Injection 架构机制启用循环，再用 Initial-policy Distillation 在模型自身推理轨迹上蒸馏适配，Qwen3-0.6B 平均提升 10.5 分、Q
- **2612.48144** Unified video compression for human and machine vision（8/8/7/4）：该框架让视频理解与重建共享同一组空间锚点：适配的 VLM 直接从压缩特征答题（不重建图像），单步扩散模型用同一批锚点加帧间紧凑变化表示完成重建；4 个视频问答基准上精度与原始模型在未压缩帧上的差距在 1 个百分点以内，3 个重建数据集上在 LPIPS-Alex 匹配感知质量时比特率较 HEVC 降低
- **2612.47693** ByteHand: How Many Bytes Do We Need for 2D Hand Pose Estimation?（8/9/8/5）：ByteHand 从单张 64×64 RGB 手部图像预测 21 个关节点，通过圆形相关让同一外观滤波器跨旋转/反射复用、单指独立打分并在局部骨骼坐标中细化关节位置；FreiHAND 上 PCK@0.1 达 33.07%（1,017 字节）与 55.44%（16,374 字节）。
- **2612.48925** Learning What to Keep: Online Semantic Retention for Long-Horizon LLM Contexts（8/7/8/5）：SAVOR（Slate-Aware Valuation for Online Retention）对 B+1 个潜在移除联合打分；对话轨迹结束后用一步后见之明评判每次移除后剩余记忆还能支撑多少未来任务，产生成对监督且保持推理因果性；在 LoCoMo、PersonaMem-v2、PerLTQA 上分别
- **2612.50232** Cache Complete Cone Prefill for Local-Attention Decoders（8/8/7/5）：C3P 从请求的 logits 与后续解码读取的缓存状态反向追踪依赖，只执行"完全锥形"内的计算；证明其在实数算术下精确复现两者且在只删原始操作的调度中最小，并给出每层需处理位置数的闭式表达；A100 上 BF16 Mistral-7B prefill 延迟较已做 final-layer slici
- **2612.50343** Decoupling Time and State: Non-Autonomous Semi-Linear Caching for Diffusion and Flow Transformers（7/7/8/5）：SemiLinearCache 把反向采样视作非自治 ODE，先用中心 ridge 外移去开环趋势（BF16 常数锚点精确复现），再用递归 rank-1 Good Broyden 更新只修正闭环 innovation，并用 ridge 投影保持率 κ² 门控；FLUX.1-dev 上每次跳过仅增 1
- **2612.50550** A 60.6 mW 0.386 mm^2 Automatic Speech Recognition Accelerator with K/V Local Token Merging and Phase-Aware Scheduling（8/9/7/3）：算法侧 KV-LTM 只在 K/V 投影输入上做 16-token 局部窗 token 合并（Q 投影输入保留以保证精度）；硬件侧相位感知调度让两个矩阵乘引擎在 KV-LTM 阶段并行、其余阶段流水，配合权重共享的空间复用；16 nm 实现 60.6 mW、0.386 mm²、1 GHz，性能损失可
- **2612.49216** SLMCoach: Context-Adaptive LM-Head Caching with Cross-Turn Reuse for Efficient Small Language Model Inference（8/8/7/5）：SLMCoach 形式化跨轮 LM-head 缓存问题，利用对话上下文连续性选择性保留高复用潜力的 LM-head 行并预算约束下增量更新缓存；多轮对话基准上 LM-head 足迹降 99.2%、峰值 GPU 显存降 51.5%，响应保真度与全 head 相当。
- **2612.48709** Cache Once, Adapt Loops in Looped Diffusion Language Models（7/8/7/5）：COAL 免训练地跨步携带循环状态、每层只留一份缓存，并只在状态未收敛（按状态变化量或新提交 token 的 surprisal 判断）时增加循环；对从自回归模型转换来的模型改缓存前两个循环；3 个属性的短 probe 即可配置新模型，Basil/ALoDLM 数学推理与代码生成池化准确率变化仅 -
- **2612.48623** CacheUp: Incremental Cache Transfer When Hybrid Language Models Take Turns（8/7/7/5）：CacheUp 让返回模型直接用对方的激活更新缓存而免完整前向：Gated DeltaNet 层用自己的递归在"翻译后的输入"上推进状态，全注意力层发现常用线性映射迁移 K/V 会压缩 key 范数、把注意力从迁移 token 上移开，遂按头恢复 key 范数并在长重复段锐化注意力；3 对 Qwen
- **2612.50670** Smaller Classifiers, Same Decisions: When Does Compression Save Work?（7/6/8/6）：论文比较"带误差界的压缩副本回查"、"逐位读精确权重直到确定"、"跳零输入精确计算"三种方法在 1,797 张数字图、1,280 个构造请求、998 条社交媒体评论上：4-bit 权重时 48% 的数字决策仍需精确权重且每张图至少一个决策如此；只回查不确定分类器少读 13% 权重数据、全量回查反而多
- **2612.48556** Binary Attention: Towards Computationally Efficient Large Language Models（8/8/8/5）：Binary Attention 受二分搜索启发，token 不再与全序列计算注意力分数，而是迭代式地收窄搜索空间、做选择性上下文评估，目标是逐步消除不必要的 token 交互并在保持甚至提升性能的同时降低自注意力的时空复杂度。
- **2612.47859** Red-Teaming Reasoning Monitors by Compressing Hidden Scratchpads（7/6/8/5）：Scratchpad Compression 是一种 RL 式诱发方法，通过压缩模型的隐藏推理 scratchpad 显著提高成功逃逸分数，为推理监控器提供更强红队压力测试。
- **2612.48325** ProCal-Omni: Zero-Eviction Calibration for Duration-Driven Modality Starvation in Audio-Visual LLMs（8/8/7/4）：ProCal-Omni 是锚定音视 token 平价的零调优、单遍、零 KV 驱逐控制器：早层用 Prefix-Split 注意力做全局少数派 logit 校准，融合 Triton 解码 + 纯 CPU 等预算帧重分配；三种骨干（Dense/Hybrid/Sparse MoE）四个基准上双向增益、平
- **2612.48986** Letting LLMs' Own Predictions Guide Context Compression through Attention Write Projections（8/7/8/5）：WriteAlign 把每个 attention write 投影到最可能 next token 的 log-prob 对 LM-head 输入的梯度方向上，因正负号投影都可能承载证据而对头、层求绝对值和以避免抵消；每个窗口只需一次 prefill、无反向传播无解码；1,500-token 预算下 
- **2612.49230** TokenDSP: Training-Free Prompt Compression via Spectral Residual and Information-Theoretic Analysis of Token Embeddings（8/8/8/6）：TokenDSP 把小冻结编码器的上下文嵌入轨迹当作多通道离散时间信号，用短时傅里叶变换变体恢复局部重要词，另评线性预测编码 innovation 与高斯过程条件方差两种免训练备选，加保护数字/否定/专名的规则覆盖层；与 gpt-4o-mini 端到端（SQuAD/GSM8K/HotpotQA 各 
- **2612.50036** Routing by Block Summaries Can Miss High-Scoring Keys in Compressed Sparse Attention（6/5/7/7）：论文隔离该效应：固定摘要网格原点、改变路由网格会改 24.46% 自然文档的最终预测；提出 Axis16——在 16 个 query 选定坐标上给保留 key 打分、32 候选重排 16 条注意力链接；3 个固定 Qwen3-0.6B、512 条 8K 检索例上 worst-phase 准确率 98
- **2612.50540** BB-GRPO: An Uncentered Brevity Bonus for Chain-of-Thought Compression（7/7/8/5）：BB-GRPO 给正确轨迹（即使组内有错误轨迹）加非负、非居中的 brevity bonus，大小与"比组内最长正确轨迹短多少"成比例，单一系数加权；bonus 与 policy loss 只在推理 token 上计算；Qwen3.5-4B + LoRA、8,192-token 预算下 MATH-5
- **2612.51084** Understanding the Principles and Techniques of Efficient LLM Inference（8/7/8/6）：论文建立"切换阈值"理论：当 prompt 长度落在特定区间时 prefill 用 GPU、decode 切 CPU 可降低端到端延迟，给出预测误差额外延迟界与 ±5% 吞吐不确定性下的最坏阈值；应用到已发表的 20 个模型-设备配置，19 个名义下阈值为止、16 个在 ±5% 变化下仍为正。
- **2612.51096** Scaffolding Compression, Not Latent Composition: Controlled GRPO Token Squeezing on a Variable-Loop Transformer（7/7/8/5）：在 TML 26.4B MoE 12 循环层模型上用程序生成的 d-hop 指针追踪做受控 GRPO：预算挤压的 L=3（R2）比同样挤压的 L=1（R1）token 少 30–37%（d=12 时 93.9 vs 148.5）且 320-token 上限下保持 95.8–100% 准确率，但双层逐
- **2612.50992** OmniPlex-RL: Context Compaction for Native Omni-Modal Agentic Reinforcement Learning（8/8/8/4）：OmniPlex-RL 在上下文填满前以 segment 形式压缩、把每条观测连同重开原始媒体的调用存入全模态超图记忆、每 segment 独立作为样本并以分模态移动批基线训练；12 个文本/多模态/全模态基准（5 个 held out）全部领先，平均 F1 27.0，超过 8 个基线中最强者 4.
- **2612.51042** Peacodec: Automatic Compressor Discovery with AI（8/9/9/3）：Peacodec 用 Multi-Session Recursive Self-Improvement（MS-RSI）工作流积累知识且不膨胀输入上下文；9 个数据集、5 种规格、4 个 agent 的评测中，每次约 3 小时、成本约 10 美元的运行所产压缩器在每个任务上都超过最强基线：传感数据 N

## 六、量化复现（Qwen3-0.6B，22 篇全部实跑）

全部复现位于 `scripts/quantization/<arxiv_id>/`（README.md + demo.py + 共享 `_common.py` + `_qwen_smoke.py`），
环境 `/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU），模型权重走本机 HF 缓存；
多数为小张量/单层数值模拟验证论文核心机制（非端到端伪造），并辅以 `_qwen_smoke.py` 在
**真实 Qwen3-0.6B 权重**（layer10 q/k/v/o_proj）上验证 W4/W2/混合精度量化的输出相对误差
（W4 误差 0.04-0.12，W2 误差 0.43-0.67，符合预期量级），冒烟实跑通过（约 5 秒）。

| 论文 | 验证结论 | 关键数字（实跑） |
|---|---|---|
| 2612.47642 NeoNTT | ✅ NTT 变换逐位一致 | 变换+值域检查触发 |
| 2612.48743 GGUFlash | ✅ 无损性核心机制 | row-invariant fp32 层 51/64 元素顺序敏感；bf16 一致 |
| 2612.49790 护栏审计 | ✅ 量化掩盖风险方向 | 总量掩盖 vs 逐条损失方向复现 |
| 2612.50003 OARS-KV | ✅ ERS 显著优于随机 | 恢复率 90.9% vs 11.8% |
| 2612.50015 校准数据 | ✅ 跨域共享核心通道 | 随机通道损失 13× |
| 2612.48034 WaveFit | ⚠️ 解析模型 7-8× | README 注明不可与论文 2.87× 直接比较（诚实边界） |
| 2612.49620 ReCast | ✅ 压缩-保真权衡方向 | 总变分 0.0459 vs 4-bit 0.3926 |
| 2612.50965 Tangra | ✅ 折叠恒等精确 | 逆变换折叠进 FFN 权重后 RMS 完全相等 |
| 2612.47407 SE/MORSE | ✅ 稀疏表示收益 | SE 0.647 vs prefix 0.347 |
| 2612.48059 精度陷阱 | ✅ 奇异向量泄漏机制 | RN/SR 泄漏 5.4e-2/39.9 vs 低秩银行 1.7e-6 |
| 2612.50566 GELU 动态精度 | ✅ 误差局部性假设 | EAZ 内衰减比 0.034 vs 外 0.941 |
| 2612.48228 EchoQuant | ✅ 恒等式+复用修正 | 0.30802≈0.30802；复用误差 1.43 vs 32.4 |
| 2612.50850 gauge | ✅ gauge 降误差 33% | per-row-scale FP8 缩放不变性亦验证（README 注明） |
| 2612.49014 FaP | ✅ 免训练变换编码 | FaP 改善 68.1% |
| 2612.50180 AQSpike | ✅ 整数流水线逐位一致 | 整数 vs 量化浮点参考 100% 逐位一致 |
| 2612.48579 MambaMolt | ✅ 低秩截断+迭代 SVD | RWT 读出误差 9.9% vs 纯截断 29.1% |
| 2612.50328 EntroMCU | ✅ 熵编码码率 | 1.05-1.65 bit/权重 |
| 2612.50297 Mamba 位分配 | ✅ 旋转后 row 分组占优 | gate/value 恢复收益复现 |
| 2612.47238 PrecIsing | ✅ 集成法优势 | RN 塌缩 62%；SR 集成 0.900>单 0.846>RN 0.720 |
| 2612.47715 行为审计 | ✅ sway 漂移方向 | 精度不变但漂移方向复现 |
| 2612.50342 MXFP4-BP211 | ✅ 位平面恢复 | 4-bit 0-ULP；balanced 改善 5.4%（论文 7.3%） |
| 2612.50598 FoldQuant VLA | ✅ 误差折叠 | FoldQuant 误差降 95%、分解恒等精确 |

## 七、整体分析

**本窗口主题："KV cache 与状态压缩的多样化 + 量化行为审计兴起"**。22 篇量化中 KV cache/循环状态压缩占 7 篇（50003、50015、48034、49014、48579、49620、50965），表明 W4/KV 4-bit 之后社区正转向"更细粒度的分配与免训练编码"；同时出现 3 篇审计类工作（49790 护栏检出损失、47715 行为四查、50015 校准数据敏感性），反映量化部署从"保精度"进入"保行为/保安全"阶段。蒸馏 13 篇中自蒸馏与投机解码蒸馏（47972、47627、49951、50068）延续昨日热度。

**精度效果**：Tangra（固定精度下 TPOT 最多降 2.2×）、FoldQuant VLA（误差降 95%）、MambaMolt（读出误差 9.9% vs 29.1%）与 PrecIsing（SR 集成 0.900）表现突出；审计类（47715、49790）以测量见长而非精度提升。

**压缩倍率**：EntroMCU 1.05-1.65 bit/权重、ZeroLattice（昨日已分析，本轮剔除）、48579 循环状态低秩截断、50342 每请求位平面伸缩——压缩前沿继续向"状态级"与"微控制器级"两端延伸。

**创新性**：47238（Ising 芯片感知训练）、49790（护栏检出损失计数）、48059（奇异向量泄漏机制）、50850（快速矩阵乘 gauge）为本轮机制/理论贡献最强者。

**可复现性**：22 篇量化复现全部实跑（多数正结果；48034 为解析模型已注明证据边界；50180/47238/50328 受硬件可得性限制以小张量数值验证为主）；基础分析中 50670、50036（理论/失败模式分析）门槛最低，51042（AI 自动发现压缩器）、50992（全模态 RL）门槛最高。

## 八、检索证据（arXiv 官方 HTML 网页，未使用 API）

- 分类页扫描：cs.LG、cs.CL、cs.CV、cs.AI、cs.AR 的 /list/<cat>/new 与 /list/<cat>/recent（含 cross-lists 与分页），全部条目逐条处理
- abs 页抓取：1612 篇成功、0 失败；v1 提交时间取自各 abs 页 Submission history
- 语义判定：关键词预筛 237 篇全部人工复核（5 篇历史重复排除）+ 908 篇零命中标题逐条复核；关键词仅用于排序复核，不作召回门槛
- 归窗：v1∈{12-30, 12-31, 01-01} 候选 1145 篇；语义相关 78 篇，剔除 5 篇历史重复后新增 73 篇；与 80 个历史分支 1370 个已分析 ID 交集为 0
- 阳性对照：recent 页可见窗口外相邻日期条目，确认分页覆盖完整

## 九、证据链接

- 分析所引数字均来自各论文 arXiv 摘要与 abs 页（https://arxiv.org/abs/<id>）；精读论文均基于官方 HTML 全文；基础分析未读全文处已在各 tech_analysis.md 标注证据边界。
- 历史去重集合来源：80 个远端 feature/arxiv-daily-* 分支 papers 树中的 tech_analysis.md（metadata 有 ID 而无论文树者不视为已完成）。
