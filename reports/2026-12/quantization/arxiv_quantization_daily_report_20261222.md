# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-22
- **运行日（R）**: 2026-12-23（本地时区 Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-20 ~ 2026-12-22（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-23

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 71 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1130 个 |
| 本次三天窗口原始相关候选（v1 在窗口内、语义判定相关） | 60 篇 |
| 窗口内与历史重复的 ID（已排除） | 5 个：2612.31063, 2612.31084, 2612.31103, 2612.31117, 2612.31146 |
| 本次新增分析 | 55 篇 |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

**逐日分布（v1 真实提交日）**：

- 2026-12-19（补漏日）：窗口候选 357 篇 → 相关 17 篇
- 2026-12-20：窗口候选 353 篇 → 相关 17 篇
- 2026-12-21：窗口候选 518 篇 → 相关 21 篇
- 2026-12-22（R-1）：截至运行时 arXiv 官方网页未检出当日 v1 相关论文（公告批次未覆盖），候选 0 篇
- 合计相关 60 篇 = 新增 55 + 历史重复 5

检索证据：完整扫描 arXiv 官方 HTML 分类页 cs.LG / cs.CL / cs.CV / cs.AI / cs.AR 的 new 与 recent 列表（含 cross-lists 与 show 分页，留存 67 个列表页快照），抓取 2062 篇 /abs 详情页核对 Submission history 的 v1 真实提交时间；窗口候选 1228 篇逐一读标题与摘要做语义判定。R-1=12-22 当日无公告批次；窗口内 352 篇 v1=12-19 为上轮公告批次未覆盖的补漏论文，按规范一并分析。dedup 审计字段见 metadata/2026-12/papers_index.json。

## 二、分类概览

| 类别 | 篇数 | 其中精读 | 复现 |
|---|---|---|---|
| quantization | 11 | 11 | 11 |
| pruning | 12 | 0 | 0 |
| knowledge_distillation | 10 | 0 | 0 |
| other | 22 | 0 | 0 |
| **合计** | **55** | **11** | **11** |

> 口径说明：11 篇数值权重/激活量化方法归 quantization 桶做六节精读 + Qwen3-0.6B 复现；剪枝/KD/other 共 44 篇做三节基础分析。

## 三、完整论文表（精度 / 压缩 / 创新 / 复现 均为 1–10 分）

| arXiv | 标题 | 类别 | 级别 | v1 | 精度 | 压缩 | 创新 | 复现 | 一句话结论 |
|---|---|---|---|---|---|---|---|---|---|
| 2612.33476 | FisherQuant: Trajectory-Sensitive Low-Bit Quantizatio… | quantization | 精读 | 12-21 | 9 | 6 | 9 | 5 | 轨迹 Fisher 敏感度调块尺度，免标签免校准轨迹，3-bit 下 AIME +28.1pp |
| 2612.32221 | MirrorQuant: Learnable Householder Rotations for Low-… | quantization | 精读 | 12-19 | 8 | 7 | 8 | 6 | Householder 短链参数化正交旋转，学习状态 O(d)，prefill 延迟 −29.6% |
| 2612.32523 | Evaluating the Resilience of Quantized DNN Models und… | quantization | 精读 | 12-20 | 7 | 6 | 7 | 8 | MXEI 框架：MXFP6/MXINT8 软错误韧性强于 FP16/BF16/FP8，格式影响>规模 |
| 2612.32942 | Quantize Dynamics, Not States: Tangent-Preserving Qua… | quantization | 精读 | 12-20 | 8 | 7 | 9 | 4 | 保相邻帧去噪响应差（切线）而非状态，W4A4 下 FVD −6.6%、时序一致性 +15.5% |
| 2612.31600 | Two-Matrix Transformation: Post-Training Quantization… | quantization | 精读 | 12-19 | 8 | 7 | 8 | 5 | 对偶数网络 PTQ：分支独立量化器是最大单因素（+9.11 Avg-5），attention-only TMT 81.17 |
| 2612.31837 | Lower Bounds on Layerwise Calibration Error in Post-T… | quantization | 精读 | 12-19 | 6 | 5 | 8 | 4 | PTQ 校准误差下界：位宽/辅助参数/校准数据几何三元依赖，可比较近似类表达能力 |
| 2612.31856 | Loose Bounds Move Bytes: Certifying Quantized KV Cach… | quantization | 精读 | 12-19 | 7 | 8 | 8 | 4 | KV 量化读证书：主方向舍入界+残差省略界，认证更多读取、取回更少原始 KV |
| 2612.32217 | MoE-Suika: Reusing Quantized Draft Weights for Lossle… | quantization | 精读 | 12-19 | 8 | 8 | 8 | 5 | MoE 专家卸载：量化草稿当边信息传残差，7.82 bits/权重，恢复 4.6× 提速 |
| 2612.32866 | ZipSRAdamW: Masterless 4-Bit AdamW via Emb32/LN32 Pro… | quantization | 精读 | 12-20 | 7 | 9 | 8 | 6 | 删 FP32 主副本的 4-bit AdamW：log 域量化二阶矩 + BF16 SR 主权重，3.10–3.70 B/p |
| 2612.33574 | MxGemmini: Hardware-Software Co-design of Fused Multi… | quantization | 精读 | 12-21 | 8 | 8 | 8 | 4 | 融合 PE 支持 25 种 MXFP 格式对，混精能效 2.0–2.7× 均匀 MXFP8，等能量困惑度 −19% |
| 2612.34098 | INT4 Is All You Need: A Unified Theory of Computing | quantization | 精读 | 12-21 | 6 | 8 | 9 | 7 | INT4+位平面切片+定点超累加作通用算术原子：无浮点漂移，跨推理/训练/科学计算 |
| 2612.32834 | LoopPrune: Evolutionary Module Selection with Iterati… | pruning | 基础分析 | 12-20 | 9 | 8 | 9 | 5 | LoopPrune：把剪枝变成执行路径进化搜索，部分基准压缩模型反超稠密 |
| 2612.33368 | Trust-Region On-Policy Sparse Optimization for Prunin… | pruning | 基础分析 | 12-20 | 8 | 8 | 8 | 5 | SCOUT：on-policy 数据 + KL 信任域掩码更新，高稀疏度剪枝推理模型可用 |
| 2612.33774 | Fast and Accurate 2:4 Pruning with Per-Block Column P… | pruning | 基础分析 | 12-21 | 8 | 8 | 8 | 6 | 每块 64 行独立列置换的 2:4 剪枝，精度逼近非结构化、内核近 cuSPARSELt |
| 2612.33895 | GeoPrune: Task-Aware Training-Free Structured Head Pr… | pruning | 基础分析 | 12-21 | 8 | 7 | 8 | 5 | GeoPrune：冻结 VGGT 里藏任务专精子网，50% 头免微调位姿 +5.93 点 |
| 2612.32007 | Progressive Spatial-to-Semantic Visual Token Pruning … | pruning | 基础分析 | 12-19 | 8 | 8 | 8 | 5 | Ps²P：answer-loss 梯度打分的两阶段视觉 token 剪枝，88.9% 剪除保 95.8% |
| 2612.32705 | PathMambaVLM: Mamba-Driven Token Compression for Whol… | pruning | 基础分析 | 12-20 | 8 | 8 | 7 | 6 | PathMambaVLM：Mamba 把万级 patch 压定长前缀，TCGA 78.05%、FLOPs 省 4× |
| 2612.32775 | Keep What the Answer Needs: Visual Variational Token … | pruning | 基础分析 | 12-20 | 8 | 8 | 9 | 4 | VIVA：bits-back 视角答案感知变分压缩，88.9% 压缩保 98% 性能 |
| 2612.33695 | Encode, Mix, then Read: An Adapted Token-Pruning Stra… | pruning | 基础分析 | 12-21 | 7 | 7 | 7 | 6 | 无编码器全模态剪枝要联合模态顺序与深度分配，半价算力保近稠密精度 |
| 2612.32566 | Weight-Space Model Pruning | pruning | 基础分析 | 12-20 | 7 | 7 | 9 | 3 | LLM 智能体逐层闭式编辑剪枝，免梯度免重训，三模态一致优于传统方法 |
| 2612.34553 | The Relevance Trap: Self-Confirmation Drives Hallucin… | pruning | 基础分析 | 12-21 | 7 | 6 | 9 | 6 | 相关性剪枝"自确认"出幻觉：64 token 时 F1 持平但假阳性翻倍，SHARP 互补上下文救场 |
| 2612.33950 | BlackHoleMerge: Content-Adaptive Visual Token Compres… | pruning | 基础分析 | 12-21 | 8 | 8 | 7 | 5 | BlackHoleMerge：ViT K 范数当免费页面密度信号，近 70% 压缩且 OCR 近无损 |
| 2612.34850 | Fewer Tokens, Fewer Layers: Efficient Vision Token Pr… | pruning | 基础分析 | 12-21 | 8 | 7 | 8 | 4 | FlashPruner 无注意力图选 token + LoFT on-policy 蒸馏草稿，10% token 换 2× 解码 |
| 2612.33415 | Theoretical Analysis of On-Policy Distillation: Gener… | knowledge_distillation | 基础分析 | 12-20 | 7 | 5 | 8 | 6 | on-policy 蒸馏理论：Pass@1 与 Pass@k 可被同一 KL 更新此消彼长 |
| 2612.32418 | Equivalent Geometry Does Not Imply Equivalent Distill… | knowledge_distillation | 基础分析 | 12-20 | 8 | 6 | 9 | 6 | ORBIT-KD：闭式 Procrustes 旋转定蒸馏框架，9 任务 +2.25 分还快 1.7–3.2× |
| 2612.33771 | Whether to Distill Across Modalities: An Exact Gain I… | knowledge_distillation | 基础分析 | 12-21 | 7 | 6 | 8 | 6 | 跨模态蒸馏精确增益恒等式：六个标量判据决定蒸不蒸、蒸多少 |
| 2612.34239 | Where Does Capability Go? Decomposing the Cost of Com… | knowledge_distillation | 基础分析 | 12-21 | 8 | 7 | 8 | 5 | PFC：能力损失逐步归因（配方/容量/深度），折叠省 22.6% 参数但数学大损 |
| 2612.32009 | Student Anchoring for Few-Step Distillation of Unifie… | knowledge_distillation | 基础分析 | 12-19 | 7 | 6 | 7 | 5 | Student Anchoring：统计估计器锚在学生身上，少步统一蒸馏训练成本降 |
| 2612.32340 | Knowledge-Guided On-Policy Self Distillation for Medi… | knowledge_distillation | 基础分析 | 12-19 | 8 | 6 | 8 | 4 | MedKgSD：知识图谱当特权信号 + 熵校准，医学 MLLM 持续学习免奖励免外部教师 |
| 2612.32062 | Multi-Teacher On-Policy Distillation via Gated Meta-L… | knowledge_distillation | 基础分析 | 12-19 | 8 | 7 | 8 | 4 | GMOPD：门控元学习化解教师增强悖论，20 教师合成一个不掉能力的学生 |
| 2612.31820 | Stronger, Yet Not Better: Demystifying Self-Distillat… | knowledge_distillation | 基础分析 | 12-19 | 8 | 6 | 8 | 6 | OPSD 初始化应按下游蒸馏选而非精度：LD-SFT 低散度 token 加权 |
| 2612.34146 | REPRISE: Efficient Long-Context Diffusion Inference v… | knowledge_distillation | 基础分析 | 12-21 | 8 | 8 | 8 | 5 | REPRISE：选择性重放让稀疏+cache 复用扩散学生 5.05× 加速还涨 8.59 分 |
| 2612.33447 | FPD-KG: LLM-Scored Frontier Posterior Distillation fo… | knowledge_distillation | 基础分析 | 12-21 | 8 | 8 | 7 | 5 | FPD-KG：LLM 打分软标签蒸进小模型，KGQA 免在线大模型 |
| 2612.33424 | M$^3$MoE: Multi-Level Routing Capacity Allocation for… | other | 基础分析 | 12-21 | 8 | 8 | 7 | 5 | M3MoE：两级路由预算分配，跳过 91% 视觉专家激活还涨 5.57% |
| 2612.31652 | CertK: Distributed Certified Indexing for Sharded Spa… | other | 基础分析 | 12-19 | 8 | 8 | 8 | 4 | CertK：下界认证让分片稀疏注意力免全量候选收集，128 GPU 流量降 39.3× |
| 2612.32117 | Loop.xpu: Efficient Looped Language Model Inference o… | other | 基础分析 | 12-19 | 8 | 7 | 7 | 4 | Loop.xpu：投机成本感知搬到移动端 NPU，循环 LM 无损解码最高 2.75× |
| 2612.32271 | Lock Settled Tokens: Accelerating Continuous Diffusio… | other | 基础分析 | 12-19 | 8 | 8 | 8 | 6 | LST：连续扩散模型锁定稳定 token 绕过 Transformer，5.26× 吞吐还涨质量 |
| 2612.32455 | MANTA: Information-Adaptive Context Compression via M… | other | 基础分析 | 12-20 | 8 | 8 | 8 | 5 | MANTA：压缩率变连续推理期条件，信息密 context 多分 token，域内 +9.3% F1 |
| 2612.32638 | Construct Before You Repair: Surrogate Contexts for N… | other | 基础分析 | 12-20 | 8 | 8 | 7 | 6 | SurroKV：固定代理上下文离线构建非前缀 KV，+2.1~12.7% 且零线上开销 |
| 2612.33015 | PRICE: Propagation-Risk-Informed Dynamic Diffusion Ca… | other | 基础分析 | 12-20 | 8 | 8 | 8 | 6 | PRICE：局部误差×传播风险作缓存决策信号，三模型 3.5–6.9× 加速且更保真 |
| 2612.33266 | SSP: Self-Speculative Prefill | other | 基础分析 | 12-20 | 8 | 8 | 8 | 4 | ACSSP：prefill 也投机，低秩草稿+注意力验证，TTFT 1.34× 且质量反超 |
| 2612.34279 | LinTree: Hierarchical Tree Compression and Phase-Sync… | other | 基础分析 | 12-21 | 8 | 9 | 9 | 5 | LinTree：256-token 前缀让冻结模型成本与长度无关，128K NIAH 不掉点快 15.1× |
| 2612.34507 | Exploiting Token-Expert Affinity for Efficient Distri… | other | 基础分析 | 12-21 | 7 | 7 | 7 | 4 | DLM-MoE：token-专家亲和度调度，分布式扩散 MoE 提速 1.36× |
| 2612.34558 | HoltSeer: Exponential Smoothing for Robust Cache-then… | other | 基础分析 | 12-21 | 8 | 8 | 7 | 6 | HoltSeer：Holt 指数平滑预测扩散特征演化，大缓存间隔下保真更好 |
| 2612.34918 | Enabling DRAM- and Energy-Efficient Pipelined Self-Sp… | other | 基础分析 | 12-21 | 8 | 8 | 7 | 4 | 边缘循环 Transformer：一个共享 KV + 能感投机，能耗 2.0–3.5× 降、精度损失 ≤1.3% |
| 2612.31723 | Big Model, Fixed GPUs: Multi-GPU LLM Inference That F… | other | 基础分析 | 12-19 | 8 | 7 | 6 | 7 | 大模型固定 GPU 实践指南：大 chunk+TP vLLM 是 15× 单一胜利，Int4 省 9.5% 时间却丢质量 |
| 2612.31797 | ORAS: Opportunistic Runahead for Memory-Constrained A… | other | 基础分析 | 12-19 | 8 | 7 | 8 | 4 | ORAS：等待不如前进，部分 KV 起草+逐层验证，智能体任务完成最高 2.73× |
| 2612.32186 | ReSink: Why Retaining Recurrent State Breaks Attentio… | other | 基础分析 | 12-19 | 9 | 7 | 9 | 5 | ReSink：诊断"保留状态破 sink"根因，<0.7% 开销规则修好混合模型 1M token 生成 |
| 2612.34404 | ZipBack: Agentic LLM Serving with Lossless KV Compres… | other | 基础分析 | 12-21 | 8 | 9 | 7 | 4 | ZipBack：写回比写穿透省一半主机内存，无损压缩再乘 1.4× 容量 |
| 2612.33367 | ViFlow-KV: Visual-Flow Guided KV Eviction For Multimo… | other | 基础分析 | 12-20 | 8 | 8 | 8 | 5 | ViFlow-KV：视觉证据"流"进文本状态，驱逐跟住这个流，2K 预算持平且 3.74× 吞吐 |
| 2612.33628 | Cut Where Tokens Conflict, Keep What Will Be Read:Lea… | other | 基础分析 | 12-21 | 8 | 8 | 8 | 4 | 第一阶段压缩也要学习：冲突边界+写时打分+定制 merger，8× 下 KL 低 35–71% |
| 2612.31482 | Video KV Cache Compression via Coverage-Aware Selection | other | 基础分析 | 12-19 | 8 | 8 | 7 | 5 | CASK：注意力输出上界定替换代价做覆盖最大化贪心，视频 KV 压缩 +10.8% |
| 2612.32443 | RAPID: Extreme KV Cache Compression At Near-Full Qual… | other | 基础分析 | 12-20 | 9 | 9 | 8 | 5 | RAPID：二阶误差模型白嫖上下文信息，20× KV 压缩三模型差 1 分内 |
| 2612.32499 | Spend Bits Where the Renderer Looks: Observability-Gu… | other | 基础分析 | 12-20 | 8 | 8 | 8 | 4 | ORDO-GS：渲染敏感度定量"位置金贵外观可狠压"，结构约减+属性专用压缩 |
| 2612.34513 | Sensitivity-Guided Knot Allocation for Compact 2D Gau… | other | 基础分析 | 12-21 | 7 | 8 | 7 | 4 | 敏感度高就多给 knots：2D 高斯视频低存储比下质量-存储权衡占优 |

## 四、评分依据

- **2612.33476**（quantization）：免校准轨迹 Fisher 敏感度调块尺度，3-bit 下 AIME +28.1pp（精度9）；W3 分组无结构压缩（压缩6）；轨迹敏感度估计免标签免校准（创新9）；轨迹 Fisher 估计工程复杂（复现5）
- **2612.32221**（quantization）：可学习 Householder 旋转保低比特精度，prefill 延迟 −29.6%（精度8）；Householder 链参数量 O(d) vs 稠密 O(d²)（压缩7）；短链参数化正交旋转可学习（创新8）；旋转学习需联合训练（复现6）
- **2612.32523**（quantization）：MXFP6/MXINT8 软错误韧性强于 FP16/BF16/FP8（精度7）；格式本身不省位宽（压缩6）；MXEI 故障注入框架（创新7）；单层注入即可复现排序（复现8）
- **2612.32942**（quantization）：保相邻帧去噪响应差，W4A4 下 FVD −6.6%、时序一致性 +15.5%（精度8）；W4A4 激活权重同压（压缩7）；切向空间量化目标（创新9）；视频扩散管线复杂（复现4）
- **2612.31600**（quantization）：对偶数网络 PTQ，attention-only TMT 81.17（精度8）；分支独立量化器存储（压缩7）；对偶代数双线性变换（创新8）；对偶网络少见（复现5）
- **2612.31837**（quantization）：校准误差下界理论，三元依赖分析（精度6）；理论工作无压缩方法（压缩5）；位宽/辅助参数/几何下界框架（创新8）；理论推导非直接可跑（复现4）
- **2612.31856**（quantization）：KV 量化读证书认证更多读取（精度7）；认证换更少原始 KV 取回（压缩8）；主方向舍入界+残差省略界（创新8）；证书推导+谱估计复杂（复现4）
- **2612.32217**（quantization）：草稿即边信息无损专家卸载，7.82 bits/权重（精度8）；相对直接存储省码率（压缩8）；量化草稿复用为边信息（创新8）；算术编码工程（复现5）
- **2612.32866**（quantization）：删 FP32 主副本 4-bit AdamW，端到端训练无损（精度7）；3.10–3.70 B/p 训练态存储（压缩9）；log 域量化二阶矩+BF16 SR 主权重（创新8）；优化器状态改造（复现6）
- **2612.33574**（quantization）：混精等能量困惑度 −19%（精度8）；融合 PE 支持 25 种格式对（压缩8）；软硬件协同混精设计（创新8）；硬件 RTL 依赖（复现4）
- **2612.34098**（quantization）：INT4 原子跨推理/训练/科学计算无漂移（精度6）；位平面切片+超累加 INT4 表示一切（压缩8）；统一算术理论（创新9）；理论框架单元可验（复现7）
- **2612.32834**（pruning）：部分基准压缩模型反超稠密（精度9）；执行路径进化选择模块（压缩8）；剪枝即路径进化搜索（创新9）；进化搜索算力开销（复现5）
- **2612.33368**（pruning）：高稀疏度剪枝推理模型可用（精度8）；on-policy 稀疏优化（压缩8）；KL 信任域掩码更新（创新8）；on-policy 数据生成成本（复现5）
- **2612.33774**（pruning）：2:4 结构化精度逼近非结构化（精度8）；每块列置换保 2:4 稀疏（压缩8）；块级列置换算法（创新8）；置换+内核工程（复现6）
- **2612.33895**（pruning）：50% 头免微调位姿 +5.93 点（精度8）；任务专精子网免训练（压缩7）；几何任务感知头剪枝（创新8）；VGGT 冻结检查点依赖（复现5）
- **2612.32007**（pruning）：88.9% 剪除保 95.8%（精度8）；空间到语义两阶段（压缩8）；answer-loss 梯度打分（创新8）；两阶段打分管线（复现5）
- **2612.32705**（pruning）：TCGA 78.05%、FLOPs 省 4×（精度8）；万级 patch 压定长前缀（压缩8）；Mamba 前缀压缩（创新7）；WSI 数据+训练成本（复现6）
- **2612.32775**（pruning）：88.9% 压缩保 98% 性能（精度8）；bits-back 变分压缩（压缩8）；答案感知变分编码（创新9）；bits-back 编码实现难（复现3）
- **2612.33695**（pruning）：半价算力保近稠密精度（精度7）；模态序+深度联合分配（压缩7）；无编码器全模态剪枝（创新7）；多模态训练成本（复现6）
- **2612.32566**（pruning）：三模态一致优于传统剪枝（精度7）；闭式编辑免重训（压缩7）；权重空间 LLM 智能体剪枝（创新9）；LLM 智能体调用成本（复现3）
- **2612.34553**（pruning）：64 token 时 F1 持平但假阳性翻倍（精度7）；相关性陷阱诊断（压缩6）；自确认幻觉机理+SHARP 互补（创新9）；幻觉评测集构建（复现6）
- **2612.33950**（pruning）：近 70% 压缩且 OCR 近无损（精度8）；ViT K 范数免费页面密度（压缩7）；内容自适应黑洞合并（创新8）；合并策略实现（复现5）
- **2612.34850**（pruning）：10% token 换 2× 解码（精度8）；token+层联合压缩（压缩7）；无注意力图选择+on-policy 蒸馏（创新8）；on-policy 蒸馏管线（复现4）
- **2612.33415**（knowledge_distillation）：Pass@1 与 Pass@k 同一 KL 更新此消彼长（精度9）；理论工作（压缩5）；on-policy 蒸馏泛化理论（创新9）；理论分析非直接可跑（复现5）
- **2612.32418**（knowledge_distillation）：9 任务 +2.25 分还快 1.7–3.2×（精度8）；闭式旋转免搜索（压缩6）；Procrustes 旋转定目标（创新8）；旋转闭式解实现（复现6）
- **2612.33771**（knowledge_distillation）：六个标量判据决定跨模态蒸不蒸（精度7）；精确增益恒等式（压缩6）；跨模态蒸馏判据（创新8）；恒等式验证实验（复现6）
- **2612.34239**（knowledge_distillation）：折叠省 22.6% 参数但数学大损（精度8）；配方/容量/深度归因（压缩7）；能力损失分解框架（创新8）；多阶段训练归因实验（复现5）
- **2612.32009**（knowledge_distillation）：统计估计器锚学生，少步蒸馏成本降（精度8）；少步统一扩散蒸馏（压缩6）；student anchoring（创新8）；统一扩散训练复杂（复现5）
- **2612.32340**（knowledge_distillation）：医学 MLLM 持续学习免奖励（精度8）；知识图谱特权信号（压缩6）；KG+熵校准自蒸馏（创新8）；KG 构建成本（复现5）
- **2612.32062**（knowledge_distillation）：20 教师合成一个不掉能力（精度8）；门控元学习（压缩6）；教师增强悖论化解（创新8）；元学习训练成本（复现6）
- **2612.31820**（knowledge_distillation）：OPSD 初始化应按下游蒸馏选（精度8）；低散度 token 加权（压缩7）；自蒸馏初始化机理（创新8）；初始化消融实验（复现6）
- **2612.34146**（knowledge_distillation）：稀疏+cache 复用扩散学生 5.05× 加速还涨 8.59 分（精度8）；选择性重放（压缩8）；重放蒸馏推理加速（创新8）；扩散推理管线（复现5）
- **2612.33447**（knowledge_distillation）：LLM 打分软标签蒸进小模型，KGQA 免在线大模型（精度8）；前沿后验蒸馏（压缩6）；LLM 打分蒸馏（创新7）；打分管线（复现6）
- **2612.33424**（other）：跳过 91% 视觉专家激活还涨 5.57%（精度8）；两级路由预算（压缩8）；多粒度容量分配（创新9）；路由改造（复现5）
- **2612.31652**（other）：128 GPU 流量降 39.3×（精度8）；下界认证免全量收集（压缩8）；分片稀疏注意力认证（创新9）；分布式系统复杂（复现4）
- **2612.32117**（other）：循环 LM 无损解码最高 2.75×（精度8）；投机成本感知（压缩7）；NPU 调度（创新8）；移动端 NPU 依赖（复现4）
- **2612.32271**（other）：连续扩散 5.26× 吞吐还涨质量（精度8）；锁定稳定 token（压缩8）；绕过 Transformer 加速（创新8）；扩散解码内核（复现6）
- **2612.32455**（other）：域内 +9.3% F1（精度8）；压缩率连续条件化（压缩8）；Matryoshka token 信息自适应（创新9）；变长 token 训练（复现6）
- **2612.32638**（other）：+2.1~12.7% 且零线上开销（精度8）；代理上下文离线构建（压缩8）；非前缀 KV 代理（创新8）；代理构建质量依赖（复现6）
- **2612.33015**（other）：三模型 3.5–6.9× 加速且更保真（精度8）；传播风险缓存决策（压缩8）；局部误差×传播风险（创新8）；缓存决策学习（复现6）
- **2612.33266**（other）：TTFT 1.34× 且质量反超（精度8）；prefill 投机（压缩8）；低秩草稿+注意力验证（创新8）；prefill 内核改造（复现6）
- **2612.34279**（other）：128K NIAH 不掉点快 15.1×（精度9）；256-token 前缀长度无关（压缩9）；分层树压缩+相位同步（创新9）；前缀训练复杂（复现5）
- **2612.34507**（other）：分布式扩散 MoE 提速 1.36×（精度7）；token-专家亲和度调度（压缩7）；亲和度感知调度（创新7）；分布式 MoE 系统（复现4）
- **2612.34558**（other）：大缓存间隔下保真更好（精度7）；Holt 指数平滑预测特征（压缩7）；缓存-预测协同（创新7）；特征演化建模（复现4）
- **2612.34918**（other）：能耗 2.0–3.5× 降、精度损失 ≤1.3%（精度8）；共享 KV+能感投机（压缩8）；边缘管线投机（创新8）；边缘硬件依赖（复现4）
- **2612.31723**（other）：大 chunk+TP vLLM 15×（精度8）；固定 GPU 实践指南（压缩7）；推理配置经验系统研究（创新6）；多 GPU 环境依赖（复现7）
- **2612.31797**（other）：智能体任务完成最高 2.73×（精度8）；部分 KV 起草+逐层验证（压缩7）；机会性 runahead（创新8）；智能体评测环境（复现4）
- **2612.32186**（other）：<0.7% 开销修好 1M token 生成（精度8）；保留状态破 sink 诊断（压缩7）；规则修复注意力 sink（创新8）；混合模型诊断（复现5）
- **2612.34404**（other）：写回比写穿透省一半主机内存，无损再乘 1.4×（精度8）；写回缓存策略（压缩9）；无损 KV+写回（创新7）；serving 系统改造（复现4）
- **2612.33367**（other）：2K 预算持平且 3.74× 吞吐（精度8）；视觉证据流引导驱逐（压缩8）；跨模态 KV 驱逐（创新8）；VLM 推理管线（复现5）
- **2612.33628**（other）：8× 下 KL 低 35–71%（精度8）；冲突边界+写时打分（压缩8）；可学习第一阶段压缩（创新8）；merger 学习成本（复现4）
- **2612.31482**（other）：视频 KV 压缩 +10.8%（精度8）；覆盖最大化贪心（压缩8）；输出上界替换代价（创新7）；视频注意力改造（复现5）
- **2612.32443**（other）：20× KV 压缩三模型差 1 分内（精度9）；二阶误差模型（压缩9）；上下文信息白嫖（创新8）；误差模型估计（复现5）
- **2612.32499**（other）：渲染敏感度指导率失真（精度8）；结构约减+属性专用（压缩9）；可观测性引导压缩（创新8）；3DGS 管线（复现5）
- **2612.34513**（other）：低存储比下质量-存储权衡占优（精度7）；敏感度高多给 knots（压缩8）；敏感引导 knot 分配（创新7）；2D 高斯视频管线（复现4）

## 五、量化复现汇总（Qwen3-0.6B，scripts/quantization/&lt;id&gt;/）

| 论文 | 方法 | 验证状态 | 关键结果（本机实测） |
|---|---|---|---|
| 2612.31600 | TMT 对偶网络分支独立量化 | 已完成 | 分支独立 0.2464 vs 联合 0.6420 vs 直接 RTN 0.2841（综合相对误差）——独立量化器显著最优，方向与论文 +9.11 Avg-5 一致 |
| 2612.32866 | ZipSRAdamW 无 FP32 主副本 4-bit AdamW | 已完成 | log2 域分组量化二阶矩后 SR 无偏 −1.16e-14；收敛 0.009041 vs FP32 0.009220（差 1.79e-4）；存储核算 3.60 B/p |
| 2612.33476 | FisherQuant 轨迹敏感加权 | 已完成 | FP32 34.49；W3 均匀 1539.6 vs 敏感加权 1473.6；W4 58.7 vs 57.4——敏感加权两档均优，方向一致 |
| 2612.32221 | MirrorQuant Householder 旋转 | 已完成 | W4 无旋转 58.7 vs Householder(K=8) 57.8（PPL 略优）；存储比 稠密/HH=128×——旋转学习降 MSE + 线性参数优势验证 |
| 2612.32523 | MX 格式软错误韧性（MXEI） | 已完成 | E2M1 PPL~39.9 对 BER 不敏感；E3M2~34.48、E4M3~34.44 近 FP32 且 1e-2 BER 下微扰——格式间韧性排序 E4M3≈E3M2>E2M1 与论文一致 |
| 2612.32942 | TangentQuant 切向保持量化 | 已完成 | W3 PPL 44.24、W4 37.09/37.20；切向保真度随位宽改善（0.157→0.081）；λ=0/1 数值相同——λ 未改变裁剪选择，局限已如实记录 |
| 2612.31837 | 量化校准误差下界标度律 | 已完成 | 位宽 2/3/4/8 → 误差 0.491/0.193/0.085/0.0056（指数下降）；组 32/64/128 → 0.153/0.171/0.193；低秩 r4/16/64 → 0.160/0.141/0.095——标度趋势验证 |
| 2612.32217 | MoE-Suika 草稿边信息算术编码 | 已完成 | 独立 3.25 vs 边信息 2.70 vs 直接 NF4 4.12 bits/权重；最大恢复误差 4.66e-10（直方图近似，近似无损）——边信息省 17% |
| 2612.33574 | MxGemmini 混精 MX 格式 | 已完成 | 均匀 MXFP8 37.2 / attn=E4M3 混精 258.9 / mlp=E4M3 混精 511.1 / 均匀 MXFP6 333.5——attention 比 MLP 敏感；E2M1 全模型不可用（5e13）；论文混精趋势未在小模型上复现，如实记录 |
| 2612.31856 | KeyWi 量化 KV 读取认证 | 已完成 | 证书上界 27.8 ≥ 实际 3.05（sound）；但 8 主方向下残差大，认证比例全 τ 档为 0——小设定下证书松，未展示认证优势，如实记录 |
| 2612.34098 | INT4 位平面切片+超累加 | 已完成 | 6 片重建误差 4.77e-07 ≤ 理论界 9.5e-07；超累加顺序无关差=0；整数 matmul vs 浮点路径差 1.9e-07；与 FP32 差距恰为 INT4 量化误差 0.1647 |

环境：macOS / Python 3.9 / torch 2.8.0 CPU / transformers 4.57.6 / Qwen3-0.6B（已缓存）。全部 demo 通过语法检查与实际运行，每目录含 README.md + demo.py + run.log + results.json；负结果与机理差异均如实记录。

## 六、主题观察

1. **量化正交变换参数化成主线**：MirrorQuant（Householder 链 O(d) 参数）、ORBIT-KD（Procrustes 旋转定蒸馏目标）都在用"低参数正交变换"替代稠密结构，存储/训练成本随维度线性化是本窗口的 shared trick。
2. **复现忠诚报告三个负结果**：MxGemmini 的"混精优于均匀"在 0.6B 小模型上反转（E3M2 悬崖）、KeyWi 证书在小设定下认证率为 0、TangentQuant 的 λ 未改变裁剪选择——均如实记录，小模型/小设定的适用边界是复现的核心价值。
3. **KV/缓存压缩继续向"可证明/可学习"演进**：CertK 下界认证、KeyWi 读取证书、RAPID 二阶误差模型、33628 可学习第一阶段压缩，启发式选择正在被可计算界和学习替代。
4. **视觉 token 剪枝的场景化**：病理（PathMambaVLM）、VLA（GeoPrune/相关性陷阱）、文档（BlackHoleMerge）各自的任务先验（answer 梯度、K 范数、bits-back）取代了通用重要性。

## 七、遗留与说明

- 11 篇量化精读基于摘要与可获取全文信息，具体数字引自摘要，证据边界已在各 tech_analysis.md 注明。
- 本批次为 R=2026-12-23 运行：分支仅含窗口新增 55 篇（12-19 补漏 17 + 12-20 17 + 12-21 21），与历史 71 分支 1130 ID 零交集；scripts/quantization 只保留 _common.py 与本次 11 个复现目录。
- R-1=2026-12-22 当日 v1 论文截至运行时未在 arXiv 官方公告批次中检出，后续运行将靠三天窗口自动回查。
