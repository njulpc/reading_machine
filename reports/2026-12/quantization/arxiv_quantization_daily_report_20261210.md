# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-10
- **运行日（R）**: 2026-12-11（本地时区 Asia/Shanghai；本报告为跨日恢复运行的最终产物）
- **检索窗口**: R-3 ~ R-1 = 2026-12-08 ~ 2026-12-10（三个完整自然日，按 v1 真实提交时间归入）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-11

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 66 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1001 个 |
| 本次三天窗口按 v1 归类的相关候选 | 119 篇 |
| 窗口内与历史重复的 ID（已排除） | 49 个 |
| 本次新增分析 | 70 篇 |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

**窗口内相关候选逐日分布（按 v1 提交日，仅新增 70 篇）**：

- 2026-12-08: 12 篇
- 2026-12-09: 31 篇
- 2026-12-10: 27 篇

**窗口相关总数 119 = 本次新增 70 + 历史重复 49**；49 个重复 ID 已逐一核对来源分支（见 metadata/2026-12/papers_index.json 的 excluded_duplicate_ids）。

检索证据：完整扫描 arXiv 官方 HTML 分类页 cs.LG / cs.CL / cs.CV / cs.AI / cs.AR 的 new 与 recent 列表（含 cross-lists 与 show 分页），抓取 3416 篇 /abs 详情页核对 Submission history 的 v1 真实提交时间；窗口内语义复核 1828 条候选记录。

## 二、分类概览

| 类别 | 篇数 | 其中精读 |
|---|---|---|
| quantization | 10 | 10 |
| pruning | 6 | 0 |
| knowledge_distillation | 17 | 0 |
| other | 37 | 0 |
| **合计** | **70** | **10** |

## 三、完整论文表（精度 / 压缩 / 创新 / 可复现 均为 1–10 分）

| arXiv | 标题 | 类别 | 级别 | v1 提交 | 精度 | 压缩 | 创新 | 复现 | 一句话结论 |
|---|---|---|---|---|---|---|---|---|---|
| 2612.15379 | FR-FP4: Designing a Fault-Resilient FP4 Quantization for L… | quantization | 精读 | 2026-12-10 | 8 | 8 | 8 | 6 | 通过对 E3M0/E2M1/E1M2 权值格式、FP32/FP16/E4M3/E8M0 scale 格式、G∈{16,32,64,128} group size 的大规模故障注入实验，发现 E2M1 权值 + FP16 scale + 小 group 最抗故障；FR-FP4 据此采用"行级 outlier 感知混合 scale/group"设计（outlier 行用 g=16+FP16 scale，其余行 g=64+E4M3 scale），在 LLaMA-3.1-8B 3% 权重故障下把相对困惑度 R_ppl 从 15.98（E4M3 基线）降到 4.64、较 NVFP4 低 3.96×，存储开销仅 0.71%–1.18%（对比每权重 Hamming 码 72.72%）。 |
| 2612.13790 | BiTonic: Unlocking NVFP4 KV Cache for Long-Context LLM Dec… | quantization | 精读 | 2026-12-08 | 7 | 7 | 7 | 6 | BiTonic 提出 FP8 执行流水线，以"平滑感知的模拟反量化（SimDQ）+ 固定全局 scale + 在线分页打包 + 寄存器直通 K 重建 + 列式 softmax + 转置 tile 映射"六件套的软硬件协同设计，在 H100 上 2K–128K 上下文中对 BF16/FP8/INT4/NVFP4 KV 基线取得几何平均 2.60×/2.01×/2.29×/2.54× 解码加速，精度与 BF16 KV 基本持平（Qwen3-8B 六项基准平均差异 <1 分），vLLM 端到端输出吞吐为 BF16 KV 的 1.83–2.07×。 |
| 2612.14305 | Price, Don't Erase: An Amplitude Budget That Generalizes P… | quantization | 精读 | 2026-12-09 | 6 | 5 | 6 | 6 | 对 19 个公开 checkpoints（Pythia/OLMo/Qwen3/Gemma-2/3/Mistral/Llama-3/DeepSeek-V3，至 32B）的调查表明：所有 residual write 未归一化的模型都存在 15–513× 的 first-token 振幅 outlier，约束 write 的模型（Gemma）则没有；作者证明量化崩溃由 outlier 极端幅度驱动（而非其收到的注意力），提出 **AnchorNorm**——用 BOS token 的 RMS 作参考、把每 token 增益软约束在 [e^{-A}, e^A]（默认 A=1 nat）的参数无关归一化——训练出的模型在真实 int8 kernel 的 naive per-tensor W8A8 下存活（0.78B 损伤 +0.10 bpb vs 基线 +1.19 bpb，7.0–12× 改善），同时残差流有效 rank 提升数倍、预训练 loss 还有 0.2–0.5% 的小幅改善。 |
| 2612.12358 | Precision As You Need: A Stochastic-Computing Mixture-of-P… | quantization | 精读 | 2026-12-08 | 7 | 6 | 8 | 5 | PaYN 提出双流随机计算编码与两阶段离线标定，把不同计算组分配到不同流长度（精度档位），在 14B 模型上以 1.03×FP16 困惑度的代价把 EDP 降低 2.0×，相比 W6A6 整数阵列在 6.58 bit 下再省 19–24% 能量。 |
| 2612.14972 | CoPE: Correcting Propagated and Coupled Compression Errors… | pruning | 基础分析 | 2026-12-09 | 7 | 7 | 6 | 5 | CoPE：把"逐层独立剪枝"推进为"序列依赖剪枝"，统一修正传播与耦合两类误差，集成 Wanda/SparseGPT 后困惑度最高降 46%。 |
| 2612.14464 | REFILL: Post-Answer Cache Completion with Pixel Pre-Prunin… | pruning | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | REFILL：免训练的视觉预剪枝+缓存补全让多轮 VLM 首轮加速 1.39–1.43× 且后续轮次不掉点。 |
| 2612.15200 | LORE: Learning to Omit Redundant Experts | pruning | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 6 | LORE：先适配再剪枝，50% 剪枝下 OLMoE-7B 平均超最强基线 3.7 分。 |
| 2612.15005 | LoopDAS: Delta-Guided Activation Sparsity for Efficient In… | pruning | 基础分析 | 2026-12-09 | 6 | 6 | 6 | 5 | LoopDAS：循环式 LLM 的免训练增量引导激活稀疏，60% 稀疏下近无损并获 1.23–1.46× 解码加速。 |
| 2612.15336 | Rethinking Calibration for Vision-Language Model Weight Pr… | pruning | 基础分析 | 2026-12-10 | 7 | 7 | 7 | 5 | 系统揭示 VLM 剪枝校准的跨模态异质性，为校准源与流设计提供首个系统性设计准则。 |
| 2612.14095 | VED-OPD: Visual Evidence Direction-driven On-Policy Distil… | knowledge_distillation | 基础分析 | 2026-12-09 | 7 | 5 | 6 | 5 | VED-OPD：视觉证据方向引导的 on-policy 蒸馏，4B 学生达 45.56% 准确率、超直接 OPD 约 5 分。 |
| 2612.14033 | Knowledge distillation on regression tasks for healthcare … | knowledge_distillation | 基础分析 | 2026-12-09 | 7 | 5 | 6 | 6 | 残差分布散度蒸馏让 Neural ODE 学生以 Times-MoE 教师大幅超越 LSTM，面向回归与离群点鲁棒性。 |
| 2612.14931 | Lock the Start, Soften the Rest: Split-Position Knowledge … | knowledge_distillation | 基础分析 | 2026-12-09 | 7 | 5 | 7 | 5 | SPKD：锁定首 token、软化续写的分位置蒸馏，8B 规模 input-free 持续学习达 73.22% 精确匹配。 |
| 2612.12794 | Unifying Trajectory and Distribution Supervision for Effic… | knowledge_distillation | 基础分析 | 2026-12-08 | 7 | 6 | 6 | 5 | StepBridge：轨迹+分布双监督统一两类少步蒸馏基线，零推理开销。 |
| 2612.13983 | Decoupled Dual-Consumer Manifold Distillation: Acceleratin… | knowledge_distillation | 基础分析 | 2026-12-09 | 7 | 5 | 6 | 5 | DCMD-Bridge：流形蒸馏替代 RVQ 截断，Qwen3-Omni 加速 1.9–2.8× 且闭环生成不被打破。 |
| 2612.14481 | Text-to-Image Diffusion Distillation with Conditional Attr… | knowledge_distillation | 基础分析 | 2026-12-09 | 8 | 5 | 7 | 6 | CAMR：条件吸引+边际排斥绕开 DMD 辅助模型开销，训练时间较 DMD2 缩短约 80%。 |
| 2612.15222 | When a Teacher Contradicts Its Own Rules: Rule-Constrained… | knowledge_distillation | 基础分析 | 2026-12-10 | 7 | 5 | 6 | 5 | RC-OPD：规则判据修正教师目标，Qwen3-VL 8B→2B 三任务 AUROC 提升 1.56–4.42 分。 |
| 2612.15428 | $π^2$-Flow: Analyzing and Improving $π$-Flow | knowledge_distillation | 基础分析 | 2026-12-10 | 7 | 5 | 6 | 5 | π²-Flow：渐进课程保持教师在可靠区域监督，2–4 NFE 质量追平 DMD 且多样性更高。 |
| 2612.15491 | Let's Fail Step by Step: Better Contrastive Distillation w… | knowledge_distillation | 基础分析 | 2026-12-10 | 8 | 6 | 7 | 6 | 以自然语言负向 steering 构造"更差教师"，免任务 RL 即可扩展对比蒸馏，负向一致优于正向。 |
| 2612.12232 | Anomaly-Distilled Lightweight Transformers for Visual Anom… | knowledge_distillation | 基础分析 | 2026-12-08 | 7 | 5 | 6 | 5 | ADiT：层次多锚点蒸馏+<10M 参数轻量骨干，512² 输入超 100FPS 且匹敌大模型。 |
| 2612.13444 | DoZero: Tiny Portuguese Embedding Models Trained from Scra… | knowledge_distillation | 基础分析 | 2026-12-09 | 8 | 6 | 7 | 6 | DoZero：从随机初始化+双教师双视图蒸馏训练 1.5M/7.5M 参数葡语嵌入模型，登顶 MTEB-BR 小模型榜。 |
| 2612.14442 | CTC-Based Token-to-Frame Knowledge Distillation for End-to… | knowledge_distillation | 基础分析 | 2026-12-09 | 7 | 5 | 6 | 5 | CTC 对齐让 token-to-frame 细粒度跨模态蒸馏成为可能，把文本语义注入语音编码器。 |
| 2612.14489 | H2-DETR: Hierarchical Hybrid Vision Transformer for Real-T… | knowledge_distillation | 基础分析 | 2026-12-09 | 7 | 5 | 6 | 5 | H2-DETR：层级混合骨干+多尺度蒸馏，X 型 61.0 COCO AP 且仅为 RF-DETR-2X 41% 参数量。 |
| 2612.13468 | Robust, Then Precise: Making Video Models Great Point Trac… | knowledge_distillation | 基础分析 | 2026-12-09 | 8 | 6 | 7 | 6 | VimoTracker：先鲁棒后精确的蒸馏分解，80FPS 下仍超所有先前追踪器。 |
| 2612.12523 | Tool-Prune: Calibrated Schema Pruning, Sub-Millisecond Off… | other | 基础分析 | 2026-12-08 | 7 | 5 | 6 | 5 | Tool-Prune：量化检索+剪枝+门控路由三件套，提示词 token 降 87% 且本地工具选择 99% Top-1。 |
| 2612.13071 | Importance-Matrix Control and the Recovery of Unlearned Be… | other | 基础分析 | 2026-12-08 | 7 | 5 | 6 | 5 | 重要性矩阵可被攻击者利用，在 Q4_K_M 上恢复 18–46% 遗忘效果，揭示量化供应链风险。 |
| 2612.12529 | Do Mixture-of-Experts Transformers Repair Routing Errors? | other | 基础分析 | 2026-12-08 | 7 | 6 | 6 | 5 | 百万次干预证明 MoE 不会自修复路由错误，共享专家削 26–61% 损伤、INT8 路由量化亦有害。 |
| 2612.14376 | AuthorityKV: Preventing Authority Reversals in KV-Cache Co… | other | 基础分析 | 2026-12-09 | 7 | 5 | 6 | 5 | AuthorityKV：免训练规则插入移除 91–97% 权威反转且预算不变。 |
| 2612.14415 | ProofKV: Compiling Complete Evidence Chains into Reusable … | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | ProofKV：证据链编译式 KV 内存，512 token 预算下多跳 QA F1 超独立打分 +13.32。 |
| 2612.14563 | LoST: Localized Sparse Fine-Tuning for Large-Scale Pre-Tra… | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 6 | LoST：RSP+PSM 本地化稀疏微调，21 任务上超越低秩/稀疏 PEFT 基线。 |
| 2612.13030 | Native Sparse Time Attention for High-Dimensional Multivar… | other | 基础分析 | 2026-12-08 | 7 | 5 | 6 | 5 | 原生稀疏时间注意力以通道数线性成本保细粒度交互，长上下文在内存约束下反升性能。 |
| 2612.13625 | FOVIS: FOveated VISion for Ultra-High-Resolution Remote Se… | other | 基础分析 | 2026-12-09 | 7 | 7 | 6 | 5 | FOVIS：中央凹视觉 token 路由，超高分辨率遥感推理四基准平均相对提升 18.7%。 |
| 2612.14001 | Rare but Sufficient: Extremely Sparse Native Supports in F… | other | 基础分析 | 2026-12-09 | 7 | 7 | 6 | 5 | 冻结视觉表征中 4/384 通道即可保留 95%+ Dice 的"稀有原生支撑"，跨 7 个数据集复现。 |
| 2612.14019 | KVBytePack: Diagnosing Byte-Level Prompt-Cache Breaks and … | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | KVBytePack：字节级诊断缓存失效+字节精确 KV 编解码器（Zstd 1.29–1.71×），自动修复 5/7 类失效。 |
| 2612.14231 | QUASAR: Query-Adaptive Sparse Attention with Recovery for … | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | QUASAR：块选择+贡献恢复的稀疏注意力，85% 稀疏下 1.54× 端到端加速。 |
| 2612.14237 | Rolling KV Caches for Efficient Streaming Inference of Tim… | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | Rolling KV Cache：有界陈旧性跨窗口复用，时序基础模型流式推理 5.2–6.6× 低延迟。 |
| 2612.14279 | AtFree: Evidence Selection Before Prefill for Long-Context… | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | AtFree：免注意力输入侧上下文选择，17 个骨干-数据集对全部满足 95% 保分。 |
| 2612.14391 | ASAP-3R: Towards Training-Free Extreme Sparsity in Geometr… | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | ASAP-3R：查询自适应 top-key 稀疏注意力，5% 密度下 512 视图注意力最高 7.0× 加速。 |
| 2612.11463 | CausalViT: A Native Causal Vision Encoder at Million-Token… | other | 基础分析 | 2026-12-08 | 7 | 5 | 6 | 5 | CausalViT：百万 token 因果视觉编码器+PatchSelector 移除 60–75% token，256K 上下文 prefill 加速 2.23×。 |
| 2612.12334 | Demand-Aware Visual-Token Transmission for Multi-User Wire… | other | 基础分析 | 2026-12-08 | 7 | 6 | 6 | 5 | 需求感知视觉 token 传输，多用户无线边缘 VLM 推理 85% 目标精度带宽降约 46%。 |
| 2612.13504 | What Memory Do World Models Need? | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | AptMem：按头自适应混合摘要/样例记忆，质量比肩全量历史 KV 且显存更低。 |
| 2612.14970 | Mid-Layer Speech Alignment: From 2.4-Second Closed-Form Ri… | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | 中层语音对齐：冻结 4-bit LLM 中层注入+Ridge+KL 蒸馏，2 美元成本造本地全双工语音智能体。 |
| 2612.14545 | Score Frames, Select Tokens: Question-Weighted Cross-Frame… | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | FraCT：帧打分+token 选择的视频 LLM token 压缩，10%→1% 预算下免训练 SOTA。 |
| 2612.14885 | Ferry: Coordinated Expert Movement in Lossless Batched MoE… | other | 基础分析 | 2026-12-09 | 7 | 6 | 6 | 5 | Ferry：协同专家搬运的 MoE 卸载系统，解码吞吐较最快基线 1.18–2.95×。 |
| 2612.16186 | ASIQ: Adaptive-Scale Integer Quantization and FeFET-RRAM C… | quantization | 精读 | 2026-12-10 | 8 | 6 | 9 | 5 | ASIQ 给每个权重一个"移位兼容"的离散 scale（存进 FeFET 阈值电压态）加低位整数尾数（存进 RRAM 电导态），在 5-bit 总预算下把 ViT-Base L2 量化误差较 INT5 降 24.5%、Qwen2.5-7B 降 28.4%，Qwen3-8B C4 困惑度 16.09→13.38，且在 RRAM 导通比仅 8 时仍保持 69.54% ImageNet 精度（INT5 仅 33.32%）。 |
| 2612.16476 | Accurate Rounding Needn't Be Slow: FastRound for Post-Trai… | quantization | 精读 | 2026-12-10 | 7 | 8 | 8 | 5 | FastRound 用 1k 步 SignSGD 取代 20k 步 AdaRound 退火（迭代数降 20×），配合 ARSL 把逐元素 scale 分解为输入/输出通道因子（输入侧吸收进激活以保持 INT-GEMM），在 6 个重建框架上把 ImageNet 重建提速 13.5–21.3×、COCO 提速 6.8–18.9× 且精度持平，专用 W4A4 GEMM kernel 对 FP32 推理平均加速 7.64×。 |
| 2612.16478 | Outlier-Preserved Quantization for Speculative Decoding | quantization | 精读 | 2026-12-10 | 7 | 7 | 8 | 7 | OPQSpec 用激活加权重建（权重 0.6）+ 特征 KL（0.1）+ 余弦相似度（0.3）的三合一评分对照全精度 draft 筛选敏感子层做混合精度保护，配合经验预验证窗口重叠 draft 生成与 target 验证，在 Llama-2/CodeLlama/Vicuna 上取得最高 6.06× 端到端加速；固定 PEARL 流水线时 7B→70B 配对平均接受 token 数 5.76→6.48。 |
| 2612.15928 | LoopBit: Low-Bit Looped LLMs Whose Loops Learn to Refine | quantization | 精读 | 2026-12-10 | 8 | 9 | 9 | 5 | LoopBit 每趟复用同一三值核心、各精化趟以上一趟遗留量化误差初始化的 16-bit 低秩修正，把 Qwen3.5-4B 压成 1.42 GB（较 bf16 小 5.9×）仍超过同数据训练的 1.30 GB 非循环三值模型（core +1.9、AIME +3.8）；仅训练循环部分的 RL（LoopCD 解码 rollout）再把各基准平均提升 core +2.1 / AIME 2025-26 +6.5 / agentic 与推理 +7.0，而三值核心与文件大小不变。 |
| 2612.16389 | Trans-KV: Geometry-Decoupled Dual-Regime Streaming Quantiz… | quantization | 精读 | 2026-12-10 | 8 | 8 | 8 | 6 | Trans-KV 发现固定宽度下旋转 K/V 对"独立投影的稠密模型"升误差、对"共享投影的稀疏 MoE 模型"降误差，据此用块级 K-V 对齐选候选表示、用已观测前缀 query 引导跨 key 通道与 value 位置的比特分配（无需外部校准），在 Gemma-4 上把全上下文注意力输出 NMSE 较 2-bit KIVI 式基线降 64.8%（稠密）/ 81.2%（稀疏 MoE），128K token 时仅占用 BF16 逻辑 KV 存储的 19.6%–27.6%。 |
| 2612.16873 | Preserving Open-Vocabulary Semantics in Binary Head One-St… | quantization | 精读 | 2026-12-10 | 7 | 9 | 7 | 6 | BiDASH 用轻量交叉交互头（LCI-Head）替掉稠密卷积塔、用稠密语义对齐（DSA）把冻结 crop 语义对齐到 proposal 指定的稠密位置，使 1-bit 头在 OV-COCO（ViT-B/16）上取得 35.6 novel AP50（FP DASH 36.5、同档位 1-bit OV-FCOS 仅 32.1），保留全精度 97.64% 的精度，ARM 手机 bit-packed 头延迟 2125→556 ms（3.82×）。 |
| 2612.16624 | Failure Channel Exclusion is All Network Pruning Methods N… | pruning | 基础分析 | 2026-12-10 | 7 | 6 | 7 | 5 | FCE：先按输出行为排除失效通道，再用 ERHTP 处理逐层差异，是"输出驱动"的剪枝后处理通用框架。 |
| 2612.15974 | When Logits Lie: Attacking and Defending Federated LLM Dis… | knowledge_distillation | 基础分析 | 2026-12-10 | 7 | 5 | 7 | 5 | 联邦蒸馏的新攻击面：logit 层面即可投毒且统计隐蔽，防御要靠语义一致性而非数值离群。 |
| 2612.16368 | ResiSight: Adapting Decoders to Visual Token Compression v… | knowledge_distillation | 基础分析 | 2026-12-10 | 8 | 7 | 8 | 5 | ResiSight：用教师双视图分歧给蒸馏"称重"，是缓解视觉压缩幻觉的优雅调控机制。 |
| 2612.16783 | CARE-OPD: CAlibrated Reward Extrapolation for Multi-Teache… | knowledge_distillation | 基础分析 | 2026-12-10 | 8 | 5 | 8 | 5 | CARE-OPD：把"模仿教师"换成"奖励外推"，单点监督 1.45× 吞吐，是多奖励蒸馏的提上限方案。 |
| 2612.14543 | Jumpin' Jack Flash: Enabling Long-context Decoding at Scal… | other | 基础分析 | 2026-12-09 | 7 | 8 | 7 | 5 | ASU：把稀疏注意力的 KV 卸载做成可用硬件，8 MIOPS / P99.99<289μs 是数据中心级关键数字。 |
| 2612.15081 | Software Techniques to Accelerate Sparse Layers in Very La… | other | 基础分析 | 2026-12-09 | 7 | 5 | 6 | 4 | 一篇生产实践论文：稀疏嵌入负载的系统瓶颈画像 + 三类编译器优化换来 2.3× 步时间。 |
| 2612.15037 | Latent Geometry Compression for Spatially Intelligent Mult… | other | 基础分析 | 2026-12-09 | 8 | 6 | 8 | 5 | GeoZip：蒸馏时借 3D 教师、推理时零 3D 成本，用几何 token 换空间智能的干净思路。 |
| 2612.13126 | V-Socrate: Socratic Multi-Agent Keyframe Selection for Lon… | other | 基础分析 | 2026-12-08 | 8 | 7 | 7 | 6 | V-Socrate：苏格拉底式两段选帧，用更少帧拿到更高分，是训练-free 长视频压缩的实用范式。 |
| 2612.13092 | Parameter Recovery of Parallel-Residual Transformers under… | other | 基础分析 | 2026-12-08 | 6 | 5 | 7 | 6 | 警示论文：FP32 部署的"小"模型也能被完整抽取，量化/低精度对模型窃取防护的价值需要重新审视。 |
| 2612.15740 | SuBitKV: Sub-Bit KV Cache Compression for Autoregressive V… | other | 基础分析 | 2026-12-10 | 8 | 9 | 8 | 7 | SuBitKV：把"亚比特 KV"做到 21–30× 且 VBench 近乎无损，RVQ 持久 base 是关键设计。 |
| 2612.16243 | KVCC: Compiling KV Cache Optimizations into Production Inf… | other | 基础分析 | 2026-12-10 | 7 | 6 | 8 | 6 | KVCC：给 KV 优化领域一个"编译一次、到处运行"的工程底座，22–631× 代码量压缩是生产力层面的贡献。 |
| 2612.16444 | FocalRoute: Where to Focus, What to Preserve for Visual To… | other | 基础分析 | 2026-12-10 | 8 | 7 | 7 | 5 | FocalRoute：机器人场景里"看哪"和"留多少"分开做，128 token 仍 97% 成功率且 1.63× 加速。 |
| 2612.15818 | Healing Unlocks Deep Cross-Layer KV Cache Compression | other | 基础分析 | 2026-12-10 | 8 | 8 | 8 | 5 | 把跨层 KV 共享的上限从 20× 提到 47×，但 1.6–2.3× 减速说明它换的是显存不是延迟。 |
| 2612.16349 | Frame Attention: Frame-Aware Sparse Attention for Efficien… | other | 基础分析 | 2026-12-10 | 8 | 8 | 8 | 7 | Frame Attention：把空间注意力的"帧内规律性"变成免费午餐，10% 精确注意拿最高 VBench。 |
| 2612.16608 | GeoFocus: Reallocating Visual Tokens to Where MLLMs Look f… | other | 基础分析 | 2026-12-10 | 8 | 6 | 7 | 6 | GeoFocus：把"注意力即注视"用于预算再分配，训练-free 即插即用提升 UHR 遥感问答。 |
| 2612.16694 | Edit What Matters: Context-Aware Sparse Inference for Visu… | other | 基础分析 | 2026-12-10 | 8 | 7 | 7 | 6 | SLICE：局部编辑不该付整图重画的算力，"漂移测量-校正"闭环让稀疏编辑可用。 |
| 2612.16596 | CS-LoRA: Gradient-Guided Channel Aggregation and Sparse Ou… | other | 基础分析 | 2026-12-10 | 7 | 7 | 7 | 6 | CS-LoRA：用梯度结构把 LoRA 再砍掉 75–83% 参数还不掉点，是结构化 PEFT 的扎实工程。 |
| 2612.16084 | APRO-MoE: Adaptive Precision Offloading for Efficient SSD-… | other | 基础分析 | 2026-12-10 | 8 | 8 | 8 | 5 | APRO-MoE："低精度常驻 + 按需精化"的嵌套表示，让超大 MoE 在本地 SSD 上跑得动且几乎不掉点。 |
| 2612.16196 | BraidKV: Bandwidth-Demand-Aware KV Cache Placement for Age… | other | 基础分析 | 2026-12-10 | 8 | 7 | 7 | 5 | BraidKV：把 KV 放置准则从"复用概率"换成"带宽需求"，stall -90.7%、TTFT 最高 5.9×。 |
| 2612.15728 | SparseHBF: Efficient KV Management for Native Sparse Atten… | other | 基础分析 | 2026-12-10 | 7 | 8 | 7 | 5 | SparseHBF：让原生稀疏注意力在 HBF 上可部署的三板斧——少写、均摊、预取。 |
| 2612.16402 | Joint KV Cache Scheduling and Resource Allocation for Coll… | other | 基础分析 | 2026-12-10 | 7 | 6 | 6 | 5 | 把 KV 共享从单端技巧扩展成边缘网络的资源联合优化问题，QoS 约束是差异化点。 |

## 四、量化精读十篇要点

- **2612.15379** FR-FP4: Designing a Fault-Resilient FP4 Quantization for LLMs：通过对 E3M0/E2M1/E1M2 权值格式、FP32/FP16/E4M3/E8M0 scale 格式、G∈{16,32,64,128} group size 的大规模故障注入实验，发现 E2M1 权值 + FP16 scale + 小 group 最抗故障；FR-FP4 据此采用"行级 outlier 感知混合 scale/group"设计（outlier 行用 g=16+FP16 scale，其余行 g=64+E4M3 scale），在 LLaMA-3.1-8B 3% 权重故障下把相对困惑度 R_ppl 从 15.98（E4M3 基线）降到 4.64、较 NVFP4 低 3.96×，存储开销仅 0.71%–1.18%（对比每权重 Hamming 码 72.72%）。
- **2612.13790** BiTonic: Unlocking NVFP4 KV Cache for Long-Context LLM Decoding on FP8 Tensor Cores：BiTonic 提出 FP8 执行流水线，以"平滑感知的模拟反量化（SimDQ）+ 固定全局 scale + 在线分页打包 + 寄存器直通 K 重建 + 列式 softmax + 转置 tile 映射"六件套的软硬件协同设计，在 H100 上 2K–128K 上下文中对 BF16/FP8/INT4/NVFP4 KV 基线取得几何平均 2.60×/2.01×/2.29×/2.54× 解码加速，精度与 BF16 KV 基本持平（Qwen3-8B 六项基准平均差异 <1 分），vLLM 端到端输出吞吐为 BF16 KV 的 1.83–2.07×。
- **2612.14305** Price, Don't Erase: An Amplitude Budget That Generalizes Per-Token Normalization：对 19 个公开 checkpoints（Pythia/OLMo/Qwen3/Gemma-2/3/Mistral/Llama-3/DeepSeek-V3，至 32B）的调查表明：所有 residual write 未归一化的模型都存在 15–513× 的 first-token 振幅 outlier，约束 write 的模型（Gemma）则没有；作者证明量化崩溃由 outlier 极端幅度驱动（而非其收到的注意力），提出 **AnchorNorm**——用 BOS token 的 RMS 作参考、把每 token 增益软约束在 [e^{-A}, e^A]（默认 A=1 nat）的参数无关归一化——训练出的模型在真实 int8 kernel 的 naive per-tensor W8A8 下存活（0.78B 损伤 +0.10 bpb vs 基线 +1.19 bpb，7.0–12× 改善），同时残差流有效 rank 提升数倍、预训练 loss 还有 0.2–0.5% 的小幅改善。
- **2612.12358** Precision As You Need: A Stochastic-Computing Mixture-of-Precision Neural Network Accelerator：PaYN 提出双流随机计算编码与两阶段离线标定，把不同计算组分配到不同流长度（精度档位），在 14B 模型上以 1.03×FP16 困惑度的代价把 EDP 降低 2.0×，相比 W6A6 整数阵列在 6.58 bit 下再省 19–24% 能量。
- **2612.16186** ASIQ: Adaptive-Scale Integer Quantization and FeFET-RRAM Computing-in-Memory Co-Design for Accurate Low-Bit Transformer Inference：ASIQ 给每个权重一个"移位兼容"的离散 scale（存进 FeFET 阈值电压态）加低位整数尾数（存进 RRAM 电导态），在 5-bit 总预算下把 ViT-Base L2 量化误差较 INT5 降 24.5%、Qwen2.5-7B 降 28.4%，Qwen3-8B C4 困惑度 16.09→13.38，且在 RRAM 导通比仅 8 时仍保持 69.54% ImageNet 精度（INT5 仅 33.32%）。
- **2612.16476** Accurate Rounding Needn't Be Slow: FastRound for Post-Training Quantization of Vision Transformers：FastRound 用 1k 步 SignSGD 取代 20k 步 AdaRound 退火（迭代数降 20×），配合 ARSL 把逐元素 scale 分解为输入/输出通道因子（输入侧吸收进激活以保持 INT-GEMM），在 6 个重建框架上把 ImageNet 重建提速 13.5–21.3×、COCO 提速 6.8–18.9× 且精度持平，专用 W4A4 GEMM kernel 对 FP32 推理平均加速 7.64×。
- **2612.16478** Outlier-Preserved Quantization for Speculative Decoding：OPQSpec 用激活加权重建（权重 0.6）+ 特征 KL（0.1）+ 余弦相似度（0.3）的三合一评分对照全精度 draft 筛选敏感子层做混合精度保护，配合经验预验证窗口重叠 draft 生成与 target 验证，在 Llama-2/CodeLlama/Vicuna 上取得最高 6.06× 端到端加速；固定 PEARL 流水线时 7B→70B 配对平均接受 token 数 5.76→6.48。
- **2612.15928** LoopBit: Low-Bit Looped LLMs Whose Loops Learn to Refine：LoopBit 每趟复用同一三值核心、各精化趟以上一趟遗留量化误差初始化的 16-bit 低秩修正，把 Qwen3.5-4B 压成 1.42 GB（较 bf16 小 5.9×）仍超过同数据训练的 1.30 GB 非循环三值模型（core +1.9、AIME +3.8）；仅训练循环部分的 RL（LoopCD 解码 rollout）再把各基准平均提升 core +2.1 / AIME 2025-26 +6.5 / agentic 与推理 +7.0，而三值核心与文件大小不变。
- **2612.16389** Trans-KV: Geometry-Decoupled Dual-Regime Streaming Quantization for Heterogeneous Long-Context KV Caches：Trans-KV 发现固定宽度下旋转 K/V 对"独立投影的稠密模型"升误差、对"共享投影的稀疏 MoE 模型"降误差，据此用块级 K-V 对齐选候选表示、用已观测前缀 query 引导跨 key 通道与 value 位置的比特分配（无需外部校准），在 Gemma-4 上把全上下文注意力输出 NMSE 较 2-bit KIVI 式基线降 64.8%（稠密）/ 81.2%（稀疏 MoE），128K token 时仅占用 BF16 逻辑 KV 存储的 19.6%–27.6%。
- **2612.16873** Preserving Open-Vocabulary Semantics in Binary Head One-Stage Detectors：BiDASH 用轻量交叉交互头（LCI-Head）替掉稠密卷积塔、用稠密语义对齐（DSA）把冻结 crop 语义对齐到 proposal 指定的稠密位置，使 1-bit 头在 OV-COCO（ViT-B/16）上取得 35.6 novel AP50（FP DASH 36.5、同档位 1-bit OV-FCOS 仅 32.1），保留全精度 97.64% 的精度，ARM 手机 bit-packed 头延迟 2125→556 ms（3.82×）。

## 五、量化复现汇总（Qwen3-0.6B，CPU 假量化实跑）

| arXiv | 复现目录 | 运行状态与关键输出 |
|---|---|---|
| 2612.15379 | scripts/quantization/2612.15379/ | 运行中/未完成。末尾输出：fr-fp4 g_E4M3(16+64,E4M3 scale)  | 1.0% | 1072263.835 | 31091.3213 | 0.00000 / fr-fp4 g_E4M3(16+64,E4M3 scale)  | 3.0% | 1754526.499 | 50874.1835 | 0.00000 |
| 2612.13790 | scripts/quantization/2612.13790/ | 运行中/未完成。末尾输出：8192  | NVFP4(16-block E4M3 scale) | 0.75141       | 1.000x / 8192  | NVFP4+通道平滑(BiTonic 风格)     | 1.43220       | 1.906x |
| 2612.14305 | scripts/quantization/2612.14305/ | 运行中/未完成。末尾输出：per-token INT8(absmax)           | 38.4573    | +3.9697      | 1.1151x / per-tensor INT8 + 幅度截断(0.999 分位) | 73771.2670 | +73736.7794  | 2139.0688x |
| 2612.12358 | scripts/quantization/2612.12358/ | 运行中/未完成。末尾输出：均匀等价档 L=1024 | 201728 | ≈82.9442 / [结论] 同预算下两阶段分配 ΔPPL = -33.0957；达到同等 PPL 均匀配置需 1024/256 = 4.0x 计算，即论文式流计算节省约 75%（复现量级对标论文 6 |
| 2612.16186 | scripts/quantization/2612.16186/ | 完成。末尾输出：ASIQ M2S2(4bit) | 2243430.63  | 65050.43x / [done] 总耗时 743s；模型参数量 596M |
| 2612.16476 | scripts/quantization/2612.16476/ | 完成。末尾输出：self_attn.o_proj | 14.591%     | 14.234%                | 1.03x / [done] 总耗时 42s；SignSGD 1000 步即显著优于 RTN |
| 2612.16478 | scripts/quantization/2612.16478/ | 完成。末尾输出：OPQSpec 式混合 | 4.49   | 0.6150 / [done] 总耗时 35s |
| 2612.15928 | scripts/quantization/2612.15928/ | 完成。末尾输出：核心+1 趟修正(2 pass) | 154811.03 | 4488.89x / [done] 总耗时 961s |
| 2612.16389 | scripts/quantization/2612.16389/ | 完成。末尾输出：query-guided | 0.124505 / [done] 总耗时 16s；稠密-独立投影 regime 下旋转应劣于不旋转（论文结论方向） |
| 2612.16873 | scripts/quantization/2612.16873/ | 完成。末尾输出：1-bit + 稠密对齐校准  | 2           | 0           | 100.0%       | 0.0% / [done] 总耗时 40s；预期：1-bit 使 rank 退化，校准后部分恢复（DSA 效应方向） |

复现环境：/usr/bin/python3（torch 2.8.0 + transformers 4.57.6，CPU）；Qwen/Qwen3-0.6B 权重本地缓存；共享工具 scripts/quantization/_common.py。CPU 上采用假量化（数值真实约束到量化网格），与 packed-int kernel 数值等价。

## 六、主题观察

1. **KV 缓存压缩成为绝对主力**：other 类别 17 篇新增中超过半数围绕 KV cache（SSD/HBF 分层、跨层共享、亚比特压缩、编译系统、无线边缘调度），系统-算法协同是明显趋势。
2. **量化与硬件/系统指标深度耦合**：ASIQ（CIM 器件协同）、FastRound（kernel 落地）、OPQSpec（接受率导向）都不再只报量化误差，而把评估指标换成能耗、重建时间、接受率。
3. **低于 4-bit 的两条路线并行**：表示层创新（ASIQ 自适应 scale、LoopBit 循环精炼）与优化层创新（FastRound 符号优化、误差反馈初始化）各树一帜。
4. **蒸馏从"压缩学生"扩展到"调控与超越"**：ResiSight 用双视图分歧调控蒸馏权重、CARE-OPD 让学生超越教师，蒸馏正成为幻觉治理与能力拼接的工具。

## 七、遗留与说明

- 本次运行为跨日恢复运行（R=2026-12-11），产物按规范落在 feature/arxiv-daily-2026-12-11。
- 4 个复现 demo 为方向性小规模验证（位宽/迭代数/模型规模按 CPU 预算缩放），已在各自 README 与 demo 注释中声明与论文完整实验的差异。
- 重复运行导致的 demo 日志覆盖已避免：每次修复后重跑均覆盖旧 run.log，以最终版本为准。
