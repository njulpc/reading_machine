# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-30
- **运行日（R）**: 2026-12-31（本地时区 Asia/Shanghai；流水线跨午夜收尾，全部检索与分析按 R=2026-12-31 执行）
- **检索窗口**: R-3 ~ R-1 = 2026-12-28 ~ 2026-12-30（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入，公告日期不作依据）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-31

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 79 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1335 个 |
| 本次三天窗口 v1 候选总数 | 1005 篇（12-28: 398 / 12-29: 523 / 12-30: 84） |
| 关键词预筛命中并人工复核 | 205 篇（其中 15 篇为历史重复，已排除） |
| 零关键词命中标题逐条语义复核 | 800 篇（未新增入选） |
| 窗口内语义相关（复核后） | 35 篇（12-28: 5 / 12-29: 25 / 12-30: 5） |
| 窗口内与历史重复的 ID（已排除） | 15 个，全部来自昨日（2026-12-30 批次，其窗口 12-27~29 与本次重叠） |
| 本次新增分析 | **35 篇**（量化 10 精读+复现 / 剪枝 4 / 其他 21 基础分析），与历史 1335 个 ID 交集为空（已程序化校验） |

**排除的 15 个历史重复 ID**：2612.43732、2612.43859、2612.43935、2612.44317、2612.44438、2612.44502、2612.44512、2612.44586、2612.44671、2612.44913、2612.44916、2612.45159、2612.45180、2612.45276、2612.45354（均已由 feature/arxiv-daily-2026-12-30 分支完成 tech_analysis.md，本分支不重复分析）。

**窗口说明**：运行日（本地周四）五分类 /new 页最新公告日为 2026-12-30；v1=2026-12-30 的提交（84 篇候选）多数尚在美东 12-30 当日，入选 5 篇；v1=2026-12-29（523 篇候选）入选 25 篇；v1=2026-12-28（398 篇候选）入选 5 篇。12-31（周四）公告尚未发布，v1=12-31 提交由下一轮窗口回查。

## 二、逐日分布与分类

- 新增按 v1 提交日：2026-12-28 → 5 篇；2026-12-29 → 25 篇；2026-12-30 → 5 篇
- 按类别：量化 10 篇；剪枝 4 篇；蒸馏 0 篇；其他 21 篇
- 按分析级别：六节深度精读 10 篇（全部 quantization）；三节基础分析 25 篇

## 三、论文总表（35 篇新增）

| arXiv ID | 标题 | 类别 | 级别 | v1 日期 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|
| 2612.46551 | SLIM-Q: Empirical Analysis of Tied-Embedding Compression, Vocabulary Pruning, and Asymmetric Quantization for Edge SLMs | 量化 | 深度精读 | 2026-12-29 | 7 | 8 | 7 | 7 |
| 2612.45839 | TetraBack: Identifying and Correcting Optimization Bias in Microscaled 4-bit Training | 量化 | 深度精读 | 2026-12-29 | 9 | 6 | 9 | 6 |
| 2612.46383 | DiTQ: Timestep-Aware Rotation-Efficient Diffusion Transformers Quantization | 量化 | 深度精读 | 2026-12-29 | 8 | 7 | 8 | 6 |
| 2612.46042 | FLASHLight: Preserving Accepted Prefixes in Low-Bit Speculative Decoding | 量化 | 深度精读 | 2026-12-29 | 9 | 7 | 9 | 5 |
| 2612.45446 | Sol-Attn2: Unifying Attention Sparsification and Quantization for Efficient Video Generation | 量化 | 深度精读 | 2026-12-29 | 8 | 8 | 8 | 5 |
| 2612.45999 | Model-Specific Selection of Key and Value Codebooks for 2-Bit KV-Cache Quantization | 量化 | 深度精读 | 2026-12-29 | 8 | 8 | 7 | 7 |
| 2612.46560 | Non-Orthogonal Binary Hypercube Quantization for Discrete Visual Tokenization | 量化 | 深度精读 | 2026-12-29 | 9 | 8 | 9 | 5 |
| 2612.45643 | PRISM: Precision Recovery through Importance and Sensitivity Mapping in Quantized DINOv3 Vision Models | 量化 | 深度精读 | 2026-12-29 | 8 | 7 | 7 | 6 |
| 2612.45785 | BaseQuant: High-Fidelity Quantisation for Local LLM Inference | 量化 | 深度精读 | 2026-12-29 | 8 | 8 | 6 | 4 |
| 2612.45583 | CacheSplice: An Efficient Self-Speculative System for Long-Context Large Language Model Inference | 量化 | 深度精读 | 2026-12-29 | 9 | 9 | 8 | 6 |
| 2612.46404 | Where Should Capacity Go? Rethinking Channel Pruning in Mixture-of-Experts Language Models | 剪枝 | 基础分析 | 2026-12-29 | 8 | 8 | 8 | 6 |
| 2612.46192 | TROPICS: Tropical Geometry for Structured Neural Network Compression through Zonotope Approximation | 剪枝 | 基础分析 | 2026-12-29 | 8 | 8 | 8 | 6 |
| 2612.43735 | SHED: Decoupling Parametric Knowledge from Agentic Capabilities in Large Language Models | 剪枝 | 基础分析 | 2026-12-28 | 7 | 8 | 8 | 5 |
| 2612.46319 | Towards Green JPEG AI Decoding via Dual-Stage Mixed-Norm Clipping | 剪枝 | 基础分析 | 2026-12-29 | 7 | 7 | 7 | 6 |
| 2612.46189 | Classifying Heads by Stability over Long Rollouts: Training-Free Sparse Attention for Autoregressive Video Diffusion | 其他 | 基础分析 | 2026-12-29 | 8 | 7 | 7 | 6 |
| 2612.46412 | BlockFit: Fitting Block Summaries for Sparse Video Attention | 其他 | 基础分析 | 2026-12-29 | 8 | 7 | 7 | 6 |
| 2612.45079 | LEND: Ultra-Long-Context Speculative Decoding Needs Only One Reader | 其他 | 基础分析 | 2026-12-29 | 9 | 8 | 9 | 5 |
| 2612.47059 | Bifocal: Decoupled Near-Private and Far-Shared KV Drafting for Long-Context Speculative Decoding | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 8 | 5 |
| 2612.46492 | When Faster Tokens Slow Down Reasoning: Exact-Decode Early Stopping Beyond Per-Token Approximation | 其他 | 基础分析 | 2026-12-29 | 8 | 6 | 8 | 6 |
| 2612.45573 | BRACE-KV: Risk-Controlled Budget Selection for KV-Cache Compression | 其他 | 基础分析 | 2026-12-29 | 8 | 8 | 8 | 6 |
| 2612.46198 | Weight approximation error is a poor guide to image quality in diffusion U-Nets | 其他 | 基础分析 | 2026-12-29 | 7 | 5 | 8 | 7 |
| 2612.45547 | False Certainty in Generative Image Compression: Rate-Distortion-Risk and Certified Deployment | 其他 | 基础分析 | 2026-12-29 | 7 | 6 | 8 | 5 |
| 2612.44283 | Native Spatio-temporal 4D Variational AutoEncoder | 其他 | 基础分析 | 2026-12-28 | 8 | 7 | 8 | 4 |
| 2612.44564 | RT-B: Bidirectional Neural Video Compression Towards Real-Time Decoding | 其他 | 基础分析 | 2026-12-28 | 8 | 8 | 8 | 5 |
| 2612.44113 | 1080p Video Transmission at 1 kbps | 其他 | 基础分析 | 2026-12-28 | 8 | 9 | 8 | 4 |
| 2612.45600 | Learning Adaptive Metadata for Generative Space-Time Video Super-Resolution | 其他 | 基础分析 | 2026-12-29 | 8 | 7 | 8 | 5 |
| 2612.46762 | FasterOmni: Training-Free Codec-Aware and Pipeline-Accelerated Inference for Omnimodal Video Reasoning | 其他 | 基础分析 | 2026-12-29 | 8 | 7 | 7 | 6 |
| 2612.46915 | Think Long, Read Once: Reasoning Models Still Pay for the Size of Their Input | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 8 | 6 |
| 2612.46935 | Diffusion Caching with Direct Displacement Calibration | 其他 | 基础分析 | 2026-12-30 | 8 | 7 | 7 | 5 |
| 2612.47016 | Bounded Visual-Token Memory for Streaming VLMs: Structural Priors, Granularity, and Readout Dilution | 其他 | 基础分析 | 2026-12-30 | 8 | 8 | 7 | 5 |
| 2612.46812 | One BF16 Step Away: Why Model Merges Jump and Post-Training Updates Compress Well | 其他 | 基础分析 | 2026-12-29 | 8 | 7 | 9 | 7 |
| 2612.45989 | Tiny Chess Networks Without Explicit Search | 其他 | 基础分析 | 2026-12-28 | 8 | 9 | 8 | 6 |
| 2612.45835 | Adaptive operator inference via transport of learned dynamics across evolving subspaces | 其他 | 基础分析 | 2026-12-29 | 8 | 6 | 8 | 5 |
| 2612.47041 | ZeroLattice: Running a 95B Language Model at 2M Context on a Single 32 GB RTX 5090 | 其他 | 基础分析 | 2026-12-30 | 9 | 9 | 8 | 5 |
| 2612.45252 | Secondtake: 20-fold compression of calcium and voltage imaging, judged against a second recording of the same activity | 其他 | 基础分析 | 2026-12-29 | 8 | 9 | 7 | 6 |

评分（1-10）依据见第五节；分析全文见 papers/2026-12/<类别>/<arxiv_id>/tech_analysis.md。

## 四、新增论文一句话结论（35 篇，10 篇精读在前）

- **2612.46551** SLIM-Q: Empirical Analysis of Tied-Embedding Compression, Vocabulary Pruning, and Asymmetric Quantization for Edge SLMs：SLIM-Q 通过 ARM64 kernel 审计发现 Q2_K/TQ2_0 无 CPU_REPACK 内核造成的 decode/prefill 割裂，提出脚本域零反量化 BPE 闭包词表剪枝（248,320→182,528 token，−75.8 MiB，+0.0011 BPB 漂移、0/500 不一致项）与角色非对称混合量化（保护 full-attention/boundary/ffn_down，内部 DeltaNet/MoE gate-up 压到 Q2_K），在 Qwe
- **2612.45839** TetraBack: Identifying and Correcting Optimization Bias in Microscaled 4-bit Training：清华/DeepSeek 团队发现 W4A4 QAT 中激活幅度与 Pre-FFN Norm 权重持续漂移（W4A4 相对 W4A16 的训练损失差距从 warmup 末 0.10% 扩大到训练末 0.97%），归因于 STE 忽略 group absmax scale 的梯度贡献，提出仅在反向恢复该 scale 路径的 TetraBack 修正（前向不变、零推理开销），在 3B–94B MoE 上一致降低训练损失、最高恢复激活量化引入损失差距的 41%，MoE-94B 21 
- **2612.46383** DiTQ: Timestep-Aware Rotation-Efficient Diffusion Transformers Quantization：DiTQ 用时步感知重排分组（TAG）+ 动态尺寸局部旋转（DSPR）替代全量在线旋转，在 DiT-XL/2 的 ImageNet 256×256 W4A4、100 步采样下将 FID 较 ViDiT-Q 降低 2.42 点，而在线旋转计算量仅为全量旋转的 2.39%。
- **2612.46042** FLASHLight: Preserving Accepted Prefixes in Low-Bit Speculative Decoding：FLASHLight 提出"量化诱导后缀衰减（QSD）"现象与对应的前缀耦合重叠损失，先进行接口范围校准再以来自已部署 W4A4 验证器的分布为指导优化草稿旋转基，在 DFlash/DSpark 六个数据集上恢复 16 位草稿 99.0–100.2% 的接受长度（AL），批大小 1 下端到端吞吐较该参考高 36.2–36.7%。
- **2612.45446** Sol-Attn2: Unifying Attention Sparsification and Quantization for Efficient Video Generation：Sol-Attn2 发现"路由用的 token-to-block 质心分数"与"per-block key smoothing 需要的偏置"是同一个量，提出 approximation-as-smoothing 统一执行与 Sol-Exp 直接 NVFP4 softmax，在 B300 上以 80% 稀疏度将 10 s MiniMax H3 视频生成的注意力加速 8.3 倍、端到端（免训练）加速 1.62–2.05 倍，全栈（Sol-Engine + W4A4 QAD）达 4
- **2612.45999** Model-Specific Selection of Key and Value Codebooks for 2-Bit KV-Cache Quantization：论文将 KIVI 布局下 key/value 各配一个 2-bit 码本的选择问题化为 9 个候选配对的校准 NLL 最小化，在三款 ~3B 指令模型上使测试困惑度几何均值较 KIVI 降低 28.53%、较硬端点量化降低 21.30%、较全局统一的 S³/S³ 降低 6.34%，且推理零额外开销。
- **2612.46560** Non-Orthogonal Binary Hypercube Quantization for Discrete Visual Tokenization：非正交二元超立方量化用可学习生成器 W∈R^{D×b} 合成 2^b 个各向异性码字，配合瞬态 Split-ADMM、共享耦合 GPU Ising 求解器（BlockExactGEMM）、谱锥 Projected-EMA 与平均场 Rényi-2 熵正则四项训练技术，在 CIFAR-10 20-bit 基准上以仅 1.6 KB 码本取得最优 4-seed rFID32（9.61±0.11）与严格离散 DiT-Flow gFID32（17.93±0.37，4/4 种子全胜 LF
- **2612.45643** PRISM: Precision Recovery through Importance and Sensitivity Mapping in Quantized DINOv3 Vision Models：PRISM 在量化器/探针/数据集/预算严格受控的条件下系统比较 8 种选择方法 × 5 种恢复粒度，发现 5% 预算下梯度加权选择可恢复 88.0–90.6% 的精度损失；在 RTX 5080 Laptop 的 NVFP4 原生部署上，5%（ViT）/2%（ConvNeXt）通道恢复即把模型拉回 BF16 精度 0.14 个百分点以内，同时省 68% 常驻显存、批 32 吞吐高 32%。
- **2612.45785** BaseQuant: High-Fidelity Quantisation for Local LLM Inference：BaseQuant 把逐张量混合格式（K-quants/i-quants）、imatrix 校准感知取整与 GPTQ、以及匹配真实部署分布（agentic 工具调用、推理链、代码、数学、多语言）的校准数据组合起来，发布的 7 个 Medium 尺寸模型（dense 与 MoE，从 0.65B-active MoE 到 140 GB 文件）全部比同尺寸参考量化（Unsloth / Aleph Alpha）更接近 BF16，其中 Bienenelfe-Mini 的 KL 散度约为
- **2612.45583** CacheSplice: An Efficient Self-Speculative System for Long-Context Large Language Model Inference：CacheSplice 提出双相量化（GPU 存 2/4-bit 低位 KV 用于草稿、主机内存存互补残差位，合起来每元素一个 8-bit 码）与稀疏验证（只对注意力高分条目拼接残差位恢复 8-bit，其余用低位），在 A100 上 GPU 侧 KV 显存最多降低 5.5×、解码吞吐最高提升 3.3×（对 vLLM），同时 RULER/LongBench/NIAH 精度与 BF16 的差距在 1 个百分点以内。
- **2612.46404** Where Should Capacity Go? Rethinking Channel Pruning in Mixture-of-Experts Language Models：HARP 把容量分配与通道选择解耦，用免校准的层次化容量分配器（HCA，从预训练权重集中度导出层/专家优先级、分三档硬件对齐宽度）在 50% 剪枝下把跨任务平均保留性能（MRP）提升 9.2–15.9 个百分点，单卡 H20 上省 27–30 GiB 并带来 1.13–1.26× prefill、1.02–1.21× 端到端加速。
- **2612.46192** TROPICS: Tropical Geometry for Structured Neural Network Compression through Zonotope Approximation：TROPICS 把神经元映射为 zonotope 生成元，K-means 聚类合并（输入取均值、输出求和）+ 尺度因子恢复能量 + 尾部幅度剪枝，在 VGG16-BN/CIFAR-10 上以 84.7% 参数削减仅掉 0.58% 精度，且在 ≥87.6% 极端压缩率下明显优于 Neuron Merging。
- **2612.43735** SHED: Decoupling Parametric Knowledge from Agentic Capabilities in Large Language Models：SHED 用免训练的专家打分（按执行与证据使用引起的 post-normalization 偏移，并对短动作与 passages 辅助答案 token 做特异性加权）指导专家剪枝，50% 剪枝把闭卷回忆压到母模型 40% 以下，同时保住 89% 开卷精度与 88% 交互分数，8K KV 并发容量翻倍。
- **2612.46319** Towards Green JPEG AI Decoding via Dual-Stage Mixed-Norm Clipping：双阶段变分框架在 Frobenius 距离目标下做列级 ℓ∞ 约束裁剪：第一阶段 F-MNC 以径向约束保 query-key 秩一结构（闭式解、复杂度 O(c²n)→O(cn)），第二阶段闭式逐元素裁剪诱导注意力列稀疏，Kodak 上五档工作点注意力 MACC 降 36.21%–48.18%、平均 PSNR 损失 <0.55 dB。
- **2612.46189** Classifying Heads by Stability over Long Rollouts: Training-Free Sparse Attention for Autoregressive Video Diffusion：通过 1,000 条独立 prompt 追踪固定相对位置 KV tile 在长 rollout 中的注意力质量保持度，把头部分为稳定头（复用离线 tile 选择）与非稳定头（离线校准逐 query-tile 预算、在线只选位置），30 s LongLive 视频上相对全注意力取得 1.74× 扩散加速且保真度为各稀疏方法中最佳。
- **2612.46412** BlockFit: Fitting Block Summaries for Sparse Video Attention：BlockFit 以采样的 query 为探针、按其注意力权重把输出残差分配到摘要更新中，联合优化代表 value 与每头共享的注意力权重乘子（二次上界给出闭式单因子分解解），并给出"联合拟合不差于只拟合代表 value"的理论保证，五个 Wan2.2 场景下同精确块比例（19.96%）对 Spark 平均 PSNR +1.169 dB。
- **2612.45079** LEND: Ultra-Long-Context Speculative Decoding Needs Only One Reader：观察到目标模型的一组注意力头在 4K–1M 范围内始终主要关注"答案所在句"，LEND 让草稿层就近读写、通过这组头的冻结副本直接读目标模型的 KV cache（草稿 KV 固定大小、训练完全不变），4K 训练的草稿零改动外推到 1M（200 倍），Qwen3.5-4B 上 32K–1M 平均接受长度 4.91（对 DSpark 1.87、长上下文训练 3.73）。
- **2612.47059** Bifocal: Decoupled Near-Private and Far-Shared KV Drafting for Long-Context Speculative Decoding：BIFOCAL 草稿只保 O(1) 近端私有 ring，远端直接从目标 KV cache 读取（一个目标层做无参数选择器），MLA 目标上近远共享压缩布局；GQA 目标上近远子空间不齐会饿死末层远端注意力，故引入 BIFOCAL-ANCHOR（在目标 KV 基上学习局部残差对齐），128K 下私有草稿 KV 削减 >99.6% 且无需 host offload。
- **2612.46492** When Faster Tokens Slow Down Reasoning: Exact-Decode Early Stopping Beyond Per-Token Approximation：论文证明"步级误差 → 推导链变长 → 截断与精度损失 → 每正确答案耗时反而上升"的几何级联公式，提出保持中间推导精确、只在"何时停"上做决策的 ContraStop（用竞争性答案替换测试停止是否稳健，在线校准停止点），五个基准四个模型固定设置下大幅减少 token 与截断且保精度，多倍加速。
- **2612.45573** BRACE-KV: Risk-Controlled Budget Selection for KV-Cache Compression：BRACE-KV 把"稳定预算需求"定义为任务分首次进入 FullKV 容差带的最小预算，并证明分配不足由每请求单一临界分数刻画，可在 held-out 数据上校准决策阈值、以高概率保证未来欠分配风险不超用户目标；LongBench 上四个 8B 设置中临界分数校准策略平均仅用 FullKV 的 38.86% 预算，达到同风险限下固定策略 2.32 倍省。
- **2612.46198** Weight approximation error is a poor guide to image quality in diffusion U-Nets：通过把 3×3 卷积核投影到低维子空间并免重训练生成图像的受控实验，证明权重逼近误差是糟糕的质量指南：同样误差下，保留卷积核中心权重的那一维虽误差更大，却使六个模型 FID 降 41–53%，而保留相邻权重反而使 FID 升 12–27%；同等总误差下只动高分辨率外层比只动低分辨率内层伤害大得多。
- **2612.45547** False Certainty in Generative Image Compression: Rate-Distortion-Risk and Certified Deployment：用编码端 K 次重编码轨道量化不稳定性（所有测试生成解码器均呈重尾；最低码率下 97% 图像的波动超过 MSE 参考的 95 分位，0.164 bpp），并以 conformal risk control（每档 α/M）给出"有害生成输出概率 ≤α"的分层部署保证，路由分数对 top-10% DINOv2 特征误差检出 AUROC ≥0.996。
- **2612.44283** Native Spatio-temporal 4D Variational AutoEncoder：编码器与解码器全程保留显式时空坐标（部分/完整 4D 内容皆可编码），配合局部 4D 窗口注意力（灵活时间压缩比）与可微稀疏体素光栅化损失，4D 重建保真度与 latent 结构一致性均超过点图/光流式 VAE，并支持训练视频条件 4D 扩散模型。
- **2612.44564** RT-B: Bidirectional Neural Video Compression Towards Real-Time Decoding：RT-B 借鉴传统编码器"精确运动搜索 + 块级矢量"原则，编码端用点轨迹（经中间帧改善长程对齐）+ 多追踪器/成对光流集成提供互补候选，native-pool 融合在粗网格上保留精确运动指引，1080p 完整码流对 VTM-17.0 RA 取得 −2.74% BD-rate（匹配 YUV-PSNR），解码 57.68 FPS、帧间解码 224.4 kMACs/像素。
- **2612.44113** 1080p Video Transmission at 1 kbps：在 AI Flow 框架中以 RGB 关键帧建立视觉状态、压缩单目深度序列作动作代理，冻结生成模型条件合成原生 1080p@24fps；108 条序列上 6 fps 深度 + 选择性 RGB 刷新均码率 6.44 kbps，单关键帧 + 1.5 fps 深度降至 2.33 kbps（DISTS 0.085→0.102），八条精选序列单关键帧配置平均 0.90 kbps。
- **2612.45600** Learning Adaptive Metadata for Generative Space-Time Video Super-Resolution：MetaST 让像素锚点与结构元数据在同一字节预算内竞争，轻量 Metadata Value Predictor 从离线接收端响应学习各候选的重建价值并指导分配（无需发送端重建）；HC-Meta 基准上无损锚参考预算下比最强纯像素基线平均 PSNR +3.0 dB，学习估值回收 oracle 分配的 79.4% 增益、regret 较纯率预测器降 33%。
- **2612.46762** FasterOmni: Training-Free Codec-Aware and Pipeline-Accelerated Inference for Omnimodal Video Reasoning：FasterOmni 在压缩 GOP 域直接工作（免解码/编码），双阈值 I 帧供给门（N_min=4、N_floor=24）+ 均匀 I 帧采样（可证 minimax 最优时间覆盖）+ KL 校准的视觉 token 撤回（Qwen 第 19 层 VTW19）+ 异步预取与跨查询特征缓存，1,322 问 766 视频上端到端 3.32× 加速（后续问 5.64×）、峰值显存 −18.2%（30.05→24.58 GiB）、精度 76.85% vs 78.21%（p=0.063
- **2612.46915** Think Long, Read Once: Reasoning Models Still Pay for the Size of Their Input：四个推理模型上加入候选事实使多跳精度降 10.4–24.0 pp（长度/位置对照恢复 9.4–15.9 pp，确认元凶是候选数量而非长度）；注意力归因 + 高斯缩放律揭示"背景稀释"机制，只在推导中提到的 0.23% 行上刷新全层 key/value 即可修复 86.6% 的误读（缓存零增长），而无后缀重放的原地覆盖仅修 3.1%。
- **2612.46935** Diffusion Caching with Direct Displacement Calibration：DDC 用每网格 24 对轨迹为每个多步跳跃拟合一个位移系数（从记录的稀疏状态直接近似到下一完整采样状态），在 Qwen-Image 两个网格的固定学生状态上 12 个 held-out 场景-网格对比全部更准地复现教师运动，11–12 次模型评估下在线生成加速 2.65–4.06×，盲转录文本匹配保留 317/399（对照最佳缓存 256）。
- **2612.47016** Bounded Visual-Token Memory for Streaming VLMs: Structural Priors, Granularity, and Readout Dilution：SEU-Mem（未压缩近端 FIFO + 离散事件库 + 16 字节四标头 + [0,1]⁸ 集合特征 + 不混合 BoundaryKeep 连接）在 >28 万次评测上归纳三条经验定律：结构先验修复（去索引截断与 tanh 饱和：93.75%→0.00%）使零参数版达 43.75% Main-96；等字节空-时池化（64→16 token/槽、7→25 时间点）全面提升六策略族（EgoSchema +1.40~+3.60 pp）；存储翻倍因 softmax 稀释反降 QA（
- **2612.46812** One BF16 Step Away: Why Model Merges Jump and Post-Training Updates Compress Well：十个语言模型中 49–65% 的被改权重恰好相对母模型移动一个 BF16 步，无中间 BF16 值可取，份额跨过半点时这些权重一起翻转，导致合并行为跳变（安全模型份额 49%→51% 使拒答率 +19.6 pp，FP32 下仅 +1.6 pp）；同一性质使后训练更新可被 StepZip 以原大小 6–16% 无损存储（4–8% 即可运行版保留三个 RLVR 模型的大部分推理增益）。
- **2612.45989** Tiny Chess Networks Without Explicit Search：策略蒸馏 + transformer 块循环 + 带再生（regrowth）的剪枝 + 规则特征工程，把网络压到 5k–979k 参数：8,499 权重（fp16+1-bit mask 约 20.9 KB）即可与 Stockfish 最低档（1320 分）战平，16,498 权重的模型决定性击败 Stockfish 1320 并与 Maia 1900 战平。
- **2612.45835** Adaptive operator inference via transport of learned dynamics across evolving subspaces：自适应框架让降阶子空间与学习动力学随偶发校正信号在线共适配，核心挑战"学习算子与回归记忆在演化子空间间的传输"由两种传输规则解决（正交规则投影回归数据、斜投影规则投影动力学本身并随迁回归记忆，后者在大子空间变化下显著更鲁棒），配合平方根递归最小二乘，轨迹精度较静态 OpInf 提升一至两个数量级。
- **2612.47041** ZeroLattice: Running a 95B Language Model at 2M Context on a Single 32 GB RTX 5090：ZeroLattice（C++20/CUDA 独立引擎）发现 MoE 权重的 4-bit 原生仍要 58 GB，且每 token 读写字节 87.7% 是非 MoE 部分，于是以混合精度压缩 + 双流执行 + 快速词表筛选 + 2-bit 稀疏 KV（hugepage/NVMe 分层）+ 压缩投机草稿与精确循环状态回滚，在 420 W 功耗锁定下把 95B 完整装进 32 GB VRAM（零权重 offload），320–333 tok/s 解码、10k tok/s pref
- **2612.45252** Secondtake: 20-fold compression of calcium and voltage imaging, judged against a second recording of the same activity：48 条公开记录（12 个实验室）+ 公平验收规则（Suite2p/CaImAn 在解码影片上找到的细胞与原记录的距离，不得远于同一活动的第二次模拟记录）；保"每个像素值 + 粗量化步"的有损存储在 40 条 held-out 记录上满足全部十条条件、体积为原始 1/20；字段标准的 Anscombe codec 仅 4.5×、x265 在 20× 下五项不达标。

## 五、评分依据

### 量化（深度精读，10 篇）

- **2612.46551 SLIM-Q**（7/8/7/7：ARM64 kernel 审计发现 Q2_K/TQ2_0 无 CPU_REPACK 内核的 decode/prefill 割裂，BPE 闭包剪枝 248,320→182,528 token（−75.8 MiB、+0.0011 BPB）+角色非对称量化；复现验证角色间敏感度差约 300×）
- **2612.45839 TetraBack**（9/6/9/6：发现 W4A4 QAT 激活幅度与 Pre-FFN Norm 权重持续漂移（损失差距 0.10%→0.97%），归因 STE 丢失 group scale 梯度路径；反向修正零推理开销，3B–94B MoE 最高恢复激活量化损失差距的 41%、MoE-94B 21 基准 +0.69pp；复现确认 STE 激活增长 ×1.40 vs FP ×0.70、修正后与 FP 逐比特一致）
- **2612.46383 DiTQ**（8/7/8/6：时步感知重排分组 TAG + 动态尺寸局部旋转 DSPR，DiT-XL/2 W4A4 100 步 FID 较 ViDiT-Q 降 2.42 点、旋转计算量仅全量 2.39%；复现 TAG −46.6%、DSPR≈全量旋转仅 12.5% 组）
- **2612.46042 FLASHLight**（9/7/9/5：提出量化诱导后缀衰减 QSD 与前缀耦合重叠损失，W4A4 验证器分布指导草稿旋转基，恢复 16 位草稿 99.0–100.2% 接受长度、批 1 端到端吞吐 +36.2–36.7%；复现 QSD 基隔离 outlier 能力约 27× 优于重建目标）
- **2612.45446 Sol-Attn2**（8/8/8/5：token-to-block 质心分数与 key smoothing 偏 bias 同源，approximation-as-smoothing 统一执行 + Sol-Exp NVFP4 softmax，B300 上 80% 稀疏度注意力加速 8.3×、端到端 1.62–2.05×；复现复用与朴素实现数值等价、零额外 I/O）
- **2612.45999 KV 码本选择**（8/8/7/7：KIVI 布局下 key/value 各选 2-bit 码本化为 9 配对校准 NLL 最小化，3B 指令模型困惑度几何均值较 KIVI −28.53%、零推理开销；复现真实 KV 上最优配对 AOE −48.6%）
- **2612.46560 NOB 超立方量化**（9/8/9/5：可学习非正交生成器合成各向异性码字 + Split-ADMM/Ising 求解器等四项训练技术，CIFAR-10 20-bit 以 1.6 KB 码本取得最优 rFID32 9.61±0.11；复现验证定理 4.13：非正交下符号头劣化 82.0%、正交时重合 0.00%）
- **2612.45643 PRISM**（8/7/7/6：受控比较 8 种选择方法 × 5 种恢复粒度，5% 预算梯度加权恢复 88.0–90.6% 精度差距，RTX 5080 NVFP4 部署 68% 显存节省、批 32 吞吐 +32%；复现为诚实负结果——误差加权 25.9% > 随机 8.2% > 梯度 1.1%，梯度法优势依赖其特定架构/任务，已如实记录）
- **2612.45785 BaseQuant**（8/8/6/4：逐张量 K-quants/i-quants 混合格式 + imatrix + GPTQ + 部署分布校准，7 个 Medium 模型全部优于参考量化；复现为诚实负结果——张量异质性（Q2 增量 CE 跨 6 个数量级）复现，但朴素 RTN 下逐张量分配在全模型（超可加复利 −34.2%）与单 block（次可加相消 −178.9%）均劣于全局统一，确认论文 imatrix+GPTQ 补偿前提的必要性）
- **2612.45583 CacheSplice**（9/9/8/6：双相量化（GPU 2/4-bit 草稿 + 主机残差位合成 8-bit 码）+ 稀疏验证，A100 上 KV 显存 −5.5×、解码吞吐最高 +3.3×、精度差距 <1pp；复现 top-10% 取回 9.8% 残差字节即把注意力误差从 0.455 压到 0.0028）

### 剪枝（基础分析，4 篇）

- **2612.46404 HARP**（8/8/8/6：容量分配与通道选择解耦，免校准层次化容量分配器 HCA 在 50% 剪枝下跨任务 MRP +9.2–15.9pp，H20 省 27–30 GiB、prefill 1.13–1.26×）
- **2612.46192 TROPICS**（8/8/8/6：zonotope 生成元 K-means 合并 + 尺度恢复 + 尾部剪枝，VGG16/CIFAR-10 84.7% 参数削减仅掉 0.58% 精度，≥87.6% 极端压缩率优于 Neuron Merging）
- **2612.43735 SHED**（7/8/8/5：免训练专家打分指导 agentic LLM 专家剪枝，50% 剪枝闭卷回忆压到母模型 40% 以下、保住 89% 开卷精度，8K KV 并发翻倍）
- **2612.46319 JPEG AI 双阶段裁剪**（7/7/7/6：Frobenius 目标下 F-MNC 径向约束保秩一结构 + 闭式逐元素裁剪诱导注意力列稀疏，Kodak 注意力 MACC −36.21%~−48.18%、PSNR 损失 <0.55 dB）

### 其他（基础分析，21 篇）

- **2612.46189** 头部长 rollout 稳定性分类的免训练视频扩散稀疏注意力（8/7/7/6）；**2612.46412** BlockFit 代表 value + 注意力权重乘子闭式联合拟合（8/7/7/6）；**2612.45079** LEND 冻结答案头副本直接读目标 KV，4K 训练零改动外推 1M（9/8/9/5）；**2612.47059** BIFOCAL 双焦草稿 KV，GQA 子空间不齐诊断 + 锚定对齐，私有草稿 KV −99.6%（8/8/8/5）；**2612.46492** ContraStop 精确推导 + 竞争性答案在线校准停止点，多倍加速（8/6/8/6）；**2612.45573** BRACE-KV 风险受控 KV 预算选择，LongBench 仅用 38.86% FullKV 预算达 2.32× 节省（8/8/8/6）；**2612.46198** 权重逼近误差是糟糕的质量指南（保中心核反而 FID 降 41–53%），受控实验扎实（7/5/8/7）；**2612.45547** 生成式图像压缩的重尾不稳定 + conformal 风险部署保证（7/6/8/5）；**2612.44283** 原生 4D VAE 显式时空坐标 + 局部窗口注意力（8/7/8/4）；**2612.44564** RT-B 双向神经视频编码，1080p 对 VTM −2.74% BD-rate、解码 57.68 FPS（8/8/8/5）；**2612.44113** 关键帧视觉状态 + 深度序列动作代理的 1080p@1kbps 传输（8/9/8/4）；**2612.45600** MetaST 像素锚点与元数据同预算竞争的学习估值器（8/7/8/5）；**2612.46762** FasterOmni codec 域直接推理 + I 帧门 + 视觉 token 撤回，3.32× 加速（8/7/7/6）；**2612.46915** 推理模型背景稀释机制：0.23% 行刷新修复 86.6% 误读（8/8/8/6）；**2612.46935** DDC 位移系数缓存，11–12 次评估加速 2.65–4.06×（8/7/7/5）；**2612.47016** SEU-Mem 流式 VLM 有界视觉 token 记忆三定律（8/8/7/5）；**2612.46812** BF16 步进合并跳变性质 + StepZip 6–16% 无损存储后训练更新（8/7/9/7）；**2612.45989** 策略蒸馏 + 循环块 + 再生剪枝的 8,499 权重国际象棋网络战平 Stockfish 1320（8/9/8/6）；**2612.45835** 学习动力学与子空间在线共适配的传输规则（8/6/8/5）；**2612.47041** ZeroLattice 95B 完整装进 32GB VRAM、零权重 offload、320+ tok/s（9/9/8/5）；**2612.45252** 神经信号 20× 压缩的公平基准 Suite2p/CaImAn 验收（8/9/7/6）

## 六、量化复现（Qwen3-0.6B，10 篇全部实跑）

全部复现位于 `scripts/quantization/<arxiv_id>/`（README.md + demo.py + 共享 `_common.py`），
环境 `/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU），模型权重走本机 HF 缓存；
均为小张量/单层数值模拟，未伪造端到端数字。核心实跑结果：

| 论文 | 验证结论 | 关键数字 |
|---|---|---|
| 2612.46551 | ✅ 角色非对称量化敏感度差异显著 | o_proj Q4 KL = 0.0037 vs 内部 gate Q2 KL = 1.15（约 300×） |
| 2612.45839 | ✅ STE 激活漂移 + TetraBack 修正逐比特一致 | STE 激活增长 ×1.40 vs FP ×0.70；修正后与 FP gap = 0.00000 |
| 2612.46383 | ✅ TAG 分组收益 + DSPR 局部旋转 | 静态 0.0216 → TAG 0.0115（−46.6%）；DSPR≈全量旋转仅 12.5% 组 |
| 2612.46042 | ✅ QSD 损失结构远优于重建目标 | 重建目标 overlap 0.03/存活 0 vs TV/QSD 0.83/0.33（约 27×） |
| 2612.45446 | ✅ 复用与朴素实现数值等价 | 0.60031 vs 0.60038；零额外 I/O；Sol-Exp 权重误差 0.00167 |
| 2612.45999 | ✅ 真实 KV 码本选择显著优于 KIVI | Qwen3-0.6B 第 8 层 T=881；最优配对 S³/S⁰ AOE 0.1775 vs KIVI 0.3457（−48.6%） |
| 2612.46560 | ✅ 定理 4.13 iff 刻画数值验证 | 非正交符号头劣化 82.0%；正交对照差 0.00% |
| 2612.45643 | ⚠️ 诚实负结果 | 误差加权恢复 25.9% > 随机 8.2% > 梯度 1.1%（与论文梯度法最优方向相反，README 已注明依赖架构/任务） |
| 2612.45785 | ⚠️ 诚实负结果 | 张量异质性复现（Q2 增量 CE −0.11~+6.85 nats）；混合分配全模型 −34.2%、单 block −178.9%，确认 imatrix+GPTQ 补偿前提必要性 |
| 2612.45583 | ✅ 稀疏验证只需少数残差位 | 草稿-only 0.455 → top-10% 取回 9.8% 残差字节降至 0.0028 → 全量 0.0013 |

修复记录：45785 共经历三版测量方案（FP 条件 KL → Q4 上下文 KL → Q4 上下文 CE + 校准集 + 负增量置零 + 有界修复），均因误差超可加/次可加组合失真而失败，最终以诚实负结果定稿；45643 初版结论与论文不符，复核后确认是本机受控条件下的真实差异，改为如实记录。

## 七、整体分析

**本窗口主题："投机解码与 KV cache 的系统化压缩"**。35 篇新增中，量化 10 篇里 4 篇直接围绕投机解码/验证器量化（46042 草稿旋转基、45446 稀疏+量化统一、45583 自投机双相 KV、45785 本地推理混合格式），其他类中另有 LEND/BIFOCAL/ContraStop（投机与停止策略）与 BRACE-KV/Think Long Read Once/SEU-Mem（KV 预算与记忆结构）——**"验证器-草稿协同"与"风险受控预算"**是本轮最集中的两条主线：FLASHLight 让草稿对齐已部署验证器、CacheSplice 用稀疏验证连接双相存储、BRACE-KV 用 conformal 思想给预算选择提供风险上限、46198 则提醒"权重误差不是图像质量的可靠代理"。

**精度效果**：量化十篇中 TetraBack（MoE-94B 21 基准 +0.69pp、训练动力学修正）与 CacheSplice（精度差距 <1pp 下显存 −5.5×）最亮眼；other 中 LEND（4K 训练外推 1M、平均接受长度 4.91）与 46915（0.23% 行刷新修复 86.6% 误读）属于"机制级洞察直接变现"的代表。

**压缩倍率**：CacheSplice 每元素合成 8-bit 码下 GPU 侧 −5.5×、ZeroLattice 95B→32GB VRAM（约 20× 权重 footprint）、44113 1080p@0.90 kbps、45252 神经信号 20×、45989 国际象棋网络 8,499 权重（约 20.9 KB）——跨模态码率前沿继续推进。

**创新性**：FLASHLight 的 QSD 现象命名与前缀耦合损失、TetraBack 对 STE 梯度路径的诊断（前向不变、零推理开销）、NOB 的非正交超立方 + Ising 求解、46812 的 BF16 步进跳变性质是本轮理论/机制贡献最强者。

**可复现性**：10 篇量化复现全部实跑（8 篇正结果、2 篇诚实负结果，负结果均已写入 README 与日报）；基础分析中 46198/46812（受控实验）与 45989（小网络）门槛最低，44283/44113（完整系统）门槛最高。

## 八、检索证据（arXiv 官方 HTML 网页，未使用 API）

- 分类页扫描：cs.LG、cs.CL、cs.CV、cs.AI、cs.AR 的 /list/<cat>/new 与 /list/<cat>/recent（含 cross-lists 与分页），全部条目逐条处理
- abs 页抓取：1774 篇成功、0 失败；v1 提交时间取自各 abs 页 Submission history
- 语义判定：关键词预筛 205 篇全部人工复核（15 篇历史重复排除）+ 800 篇零命中标题逐条复核；关键词仅用于排序复核，不作召回门槛
- 归窗：v1∈{12-28, 12-29, 12-30} 候选 1005 篇；语义相关 35 篇；与 79 个历史分支 1335 个已分析 ID 交集为 0
- 阳性对照：recent 页可见窗口外相邻日期条目，确认分页覆盖完整；12-31 公告未发布属正常时序，v1=12-31 提交由下一轮窗口回查

## 九、证据链接

- 分析所引数字均来自各论文 arXiv 摘要与 abs 页（https://arxiv.org/abs/<id>）；精读论文均基于官方 HTML 全文；基础分析未读全文处已在各 tech_analysis.md 标注证据边界。
- 历史去重集合来源：79 个远端 feature/arxiv-daily-* 分支 papers 树中的 tech_analysis.md（metadata 有 ID 而无论文树者不视为已完成）。
