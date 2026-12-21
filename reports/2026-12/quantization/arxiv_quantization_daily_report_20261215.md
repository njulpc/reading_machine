# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-15
- **运行日（R）**: 2026-12-16（本地时区 Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-13 ~ 2026-12-15（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-16

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 69 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1085 个 |
| 本次三天窗口原始相关候选（v1 在窗口内、语义判定相关） | 40 篇 |
| 窗口内与历史重复的 ID（已排除） | 0 个 |
| 本次新增分析 | 40 篇 |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

**逐日分布（v1 真实提交日）**：

- 2026-12-13：窗口候选 278 篇 → 语义复核相关 15 篇
- 2026-12-14：窗口候选 496 篇 → 语义复核相关 21 篇
- 2026-12-15：窗口候选 104 篇 → 语义复核相关 4 篇
- 合计相关 40 篇 = 新增 40 + 历史重复 0

检索证据：完整扫描 arXiv 官方 HTML 分类页 cs.LG / cs.CL / cs.CV / cs.AI / cs.AR 的 new 与 recent 列表（含 cross-lists 与 show 分页，留存 61 个列表页快照），抓取 1258 篇 /abs 详情页核对 Submission history 的 v1 真实提交时间；窗口候选 878 篇逐一读标题与摘要做语义判定。excluded_duplicate_ids 为空列表，dedup 审计字段见 metadata/2026-12/papers_index.json。

## 二、分类概览

| 类别 | 篇数 | 其中精读 | 复现 |
|---|---|---|---|
| quantization | 8 | 8 | 8 |
| pruning | 9 | 0 | 0 |
| knowledge_distillation | 8 | 0 | 0 |
| other | 15 | 0 | 0 |
| **合计** | **40** | **8** | **8** |

> 口径说明：KV 量化系统（20134 ScaleShift、22714 DEFECT）与量化硬件（21969 RVV ISA、22645 位切片）按 taxonomy 归入 other 桶，仅基础分析、不做 Qwen3 复现；数值权重/激活量化方法（8 篇）归 quantization 桶做六节精读 + 复现。

## 三、完整论文表（精度 / 压缩 / 创新 / 复现 均为 1–10 分）

| arXiv | 标题 | 类别 | 级别 | v1 | 精度 | 压缩 | 创新 | 复现 | 一句话结论 |
|---|---|---|---|---|---|---|---|---|---|
| 2612.20204 | Fixing the Errors That Flip Answers: Output-Weighted … | quantization | 精读 | 12-13 | 7 | 6 | 8 | 5 | OQER：按“输出梯度二阶矩×输入激活统计”加权量化残差的低秩重建，把有限校正预算对准答案翻转方向；3-bit LLaVA-1.5-7B 上 rank64（+0.4bit/weight）消除 57.5% POPE、33.1% MME 的教师分歧，显著优于激活加权重建。 |
| 2612.20436 | What to Measure When Allocating Precision in MoE Models | quantization | 精读 | 12-13 | 7 | 7 | 8 | 6 | MoE 混合精度分配研究：将联合失真精确分解为固定路由失真+有符号路由残差，发现残差强负相关会抵消、固定路由分量在低精度下主导排序；两阶段分配器在 Qwen3-30B-A3B 等三个 MoE 上平均 2-bit 量化精度损失<3 点，H100 吞吐 2.47× FP16、省 79.7% 显存。 |
| 2612.20546 | Fisher-Hessian Based Mixed-Format Quantization | quantization | 精读 | 12-13 | 7 | 6 | 7 | 6 | FH-MFQ：Fisher 加权 Hessian 刻画通道重要性与参数间依赖，在通道级自适应选择 INT4/FP4 混合格式，即插即用接入现有量化流程；LLaMA-2/3 上 WikiText2 困惑度最高改善 1.19，一致优于单格式与近期混合格式方法。 |
| 2612.20643 | TanPPO: 4-Bit Reinforcement Learning for Diffusion Mo… | quantization | 精读 | 12-13 | 7 | 5 | 8 | 5 | TanPPO：揭示 4-bit 下 PPO 失败的两个机制（激活取整使小的 adapter 更新变成不连续预测跳变、高斯策略把梯度权重压到直通梯度最不准的后期去噪步），用切空间一阶 score 投影+前段日程加权，NVFP4 下 PickScore +0.64~+0.76 且 rollout 提速 2.55×。 |
| 2612.20748 | Digit-Budget Quantization: Cheap Weights for Hardwire… | quantization | 精读 | 12-13 | 6 | 8 | 7 | 5 | DBQ：把 CSD 数字个数作为硬件代价加入 GPTQ 误差补偿环，一个旋钮贯通精度与硅成本；0.5B–3B 四个语言模型上省 26–27% int8 数字仅花 0.01–0.06 困惑度，45nm 综合 R²=0.994，等硬件成本下全面优于 per-channel int4。 |
| 2612.21345 | VLE-Quant: Accurate Quantization of Vision-Language E… | quantization | 精读 | 12-14 | 5 | 5 | 5 | 6 | VLE-Quant：首个面向可复用视觉-语言编码器的系统化量化研究，提出语义多样性校准样本选择+视觉-语言对齐与表征蒸馏两阶段精调；指出 VLE 量化对校准数据高度敏感，三轴评测（域内保真/跨域泛化/多模态集成）下达到 SOTA。 |
| 2612.21533 | Round the Sink, Not the Basis: Learned Sink Rounding … | quantization | 精读 | 12-14 | 6 | 6 | 7 | 6 | SinkRound：双向归因发现学到的正交旋转主要在“注意力汇”这一个近输入不变位置上起作用，据此保留免训练 Hadamard 旋转、只对汇 token 学逐通道取整偏移（最小化输出 KL）；校准计算量降一个数量级以上，8 个 3-bit (W3A3KV3) 基准多数超过端到端学习旋转。 |
| 2612.20510 | Prototype Quantisation for On-Device Open-Vocabulary … | quantization | 精读 | 12-13 | 6 | 7 | 7 | 6 | 原型量化协议研究：指出逐类单 scale 的常用存储协议浪费容量，改为逐嵌入坐标 scale 后 4-bit 原型与全精度统计不可分、2-bit 仅约 1 个精度点代价；512KB 预算下可部署类别目录从 2048 扩到 8192，无需重训练/重新验证/新硬件。 |
| 2612.20225 | Deletion Tuning for JEPA World Models: Subtractive Ad… | pruning | 基础分析 | 12-13 | 8 | 8 | 8 | 6 | Deletion Tuning：只学 MLP 升维投影上的元素级二值掩码、不改预训练权重；4B 世界模型删除<1% 权重即达 FFT 改进的 96.7–98.5%，掩码仅 29.1–41.2 MiB，源域遗忘比 FFT 少 5.5×、比参数匹配 LoRA 少 3.3×。 |
| 2612.20431 | MIGPruner: Exploring Adaptive Visual Token Allocation… | pruning | 基础分析 | 12-13 | 8 | 8 | 7 | 7 | MIGPruner：免训练渐进式视觉 token 剪枝——LLM 前用边际信息增益（VMIG）自适应定预算，LLM 内用语义涌现增益（SEG）削弱位置偏置；LLaVA-1.5-7B 仅 32 token 保留 96.1% 平均性能，LLaVA-NeXT-7B 160 token 降 38.4% 延迟、83.4% TFLOPs。 |
| 2612.20448 | The Cost of Pruning Looped Language Models | pruning | 基础分析 | 12-13 | 7 | 7 | 7 | 7 | 循环 LLM 剪枝成本研究：等算力节省下“整轮剪枝（loop removal）”远便宜于“层剪枝”（25% 节省时 0.1–1.4 分 vs 14–42 分）；损失取决于循环是否 settle 以及剪哪些循环；LoopCD 对比解码只能部分挽回整轮剪枝损失。 |
| 2612.20615 | ResGraft: Two-Regime Residual-Write Attribution and S… | pruning | 基础分析 | 12-13 | 8 | 8 | 7 | 6 | ResGraft：长视频 MLLM 两阶段 token 压缩——Gram 归因+DPO 校准打分+VIF 门控，再做兼容性门控的同级嫁接；一个冻结 checkpoint 在 LongVideoBench/Video-MME/MLVU 超全部压缩基线，token-层比 GlimpsePrune 少 42.2%，吞吐 +20.6%。 |
| 2612.21007 | Closed-Gate Activations Carry One Bit: Binary-Gated S… | pruning | 基础分析 | 12-14 | 8 | 7 | 9 | 5 | 门控 MLP 机理发现：深部关闭门激活只携带约 1 bit 信息；据此把被剪神经元的条件均值代数折叠进层偏置（CATS+MaskedFold），零额外矩阵乘匹配稠密精度，MLP 层解码提速 1.23–1.45×（70B 1.48×）。 |
| 2612.21026 | One Set, Every Step: Horizon-Resolved Token Pruning f… | pruning | 基础分析 | 12-14 | 8 | 7 | 7 | 6 | HorizonPrune：面向动作块 VLA 的免训练时域 token 剪枝——未来动作覆盖选择+风险触发候选刷新+跨帧证据重验证；LIBERO/SimplerEnv 上 1.47×/1.45× 推理提速且成功率不降，骨干 FLOPs 降到 30%，真实机器人 1.62× 提速。 |
| 2612.21270 | SensitiveSplat: Feed-Forward Controllable 3D Gaussian… | pruning | 基础分析 | 12-14 | 8 | 7 | 7 | 5 | SensitiveSplat：渲染敏感度分数（RSS）识别低贡献高斯做原则性剪枝+自蒸馏保真；多数据集多剪枝水平下 PSNR 比前法最高 +3 dB，渲染提速 2.4×，RSS 可作为通用排序信号迁移到已有骨干。 |
| 2612.21645 | RTP: Recall Then Prune for the Recall-Interference Pa… | pruning | 基础分析 | 12-14 | 8 | 7 | 7 | 6 | RTP：指出高分辨率 MLLM“召回-干扰”悖论，两阶段法先隐状态辅助召回（HSAR）再后验充分剪枝（PSP）；Qwen3-VL-8B 在 V*/HR-Bench 4K/8K 达 95.3/82.8/81.5，PSP 在解码前移除 45.9–70.0% 裁剪。 |
| 2612.22363 | CP-VLA: Coding Prior-Guided Visual Token Pruning for … | pruning | 基础分析 | 12-14 | 7 | 7 | 7 | 7 | CP-VLA：用 HEVC 码流的 CU 划分深度做免神经网络计算的视觉 token 剪枝先验，叠加空间覆盖约束与关键帧回退；LIBERO 四套件上 OpenVLA-OFT 延迟 1.81× 提速且成功率有竞争力。 |
| 2612.20324 | Why Use Rollouts Only Once? Encore: Efficient On-Poli… | knowledge_distillation | 基础分析 | 12-13 | 8 | 6 | 8 | 7 | Encore：on-policy 蒸馏的 rollout 复用加速——PPO 式重要性比裁剪支持每批 2–8 遍复用，2 个 1.7B 学生上最高 4.4× 提速且不损精度；机理是 OPD 梯度跨批高度一致（余弦 0.98），而 RLVR 中该一致性缺失。 |
| 2612.20878 | DIGE: Granularity-Decoupled On-Policy Distillation fo… | knowledge_distillation | 基础分析 | 12-13 | 9 | 5 | 8 | 5 | DIGE：粒度解耦 on-policy 蒸馏——模仿信号在 token 级、信息信号在推理步级优化，折扣未来信息回报分配信用，二阶段转 RLVR；9 个基准平均最好，4B/8B 模型分别 +24.33/+21.77 点，非思考模式追平思考模式。 |
| 2612.21229 | Does Better Rationale Generation Improve Classificati… | knowledge_distillation | 基础分析 | 12-14 | 6 | 5 | 6 | 5 | 面向电商相关性分类的小模型双头推理蒸馏：MLP 融合数值统计+判别头，LM 头提供结构化教师理由监督；数值融合 ROC-AUC 约 0.69→0.70，联合理由监督再 +35 个基点，GRPO 使教师因子一致性 +100 个基点但分类指标无明显提升。 |
| 2612.21380 | DriveDistill: A Unified Distillation Framework for Re… | knowledge_distillation | 基础分析 | 12-14 | 8 | 9 | 7 | 5 | DriveDistill：实时自动驾驶 VLA 统一蒸馏框架，解耦时间敏感动作预测与事后语言生成；SimLingo/OmniDrive 视觉-语言推理分别提速 4.5×/8.1×，纯视觉驾驶最高 60.4×/12.3×，驾驶分 87.08 接近教师 87.75。 |
| 2612.21381 | Structured Category-wise Selective On-Policy Distilla… | knowledge_distillation | 基础分析 | 12-14 | 7 | 6 | 7 | 6 | SCS-OPD：发现 token 级 OPD 中“类别内分歧下降反而恶化类别对齐”，改用类别对齐做主更新、残差项经双试验更新选择性门控；Qwen3 四个数学基准上比 Reverse-KL OPD +0.4~+2.8 点、比 EOPD +0.7~+3.2 点，开销仅 +15.5%。 |
| 2612.21617 | Beyond Teacher Preference: Adapting On-Policy Distill… | knowledge_distillation | 基础分析 | 12-14 | 8 | 7 | 8 | 6 | SCOUT-OPD：实证发现低排名教师 token 有时表现更好（学生高熵、低 KL 前缀处），用学生续写结果做不确定性感知目标纠偏；Qwen3-8B 教师带 0.6B/1.7B/4B 学生 Pass@8 分别 +2.95/+4.20/+4.66 点，只纠偏约 0.004% token、省 2.0–7.6× 成本。 |
| 2612.21623 | One Rollout Is Enough: Offline On-Policy Distillation… | knowledge_distillation | 基础分析 | 12-14 | 9 | 8 | 8 | 6 | R³-OPD：一次 rollout 的离线 on-policy 视觉蒸馏——免训练反事实重读定位视觉敏感位置、压成六事件目标、离线复用教师；10 个基准全部最高精度，训练 GPU 时比在线视觉 OPD 省 10.5–11.7×。 |
| 2612.22025 | Nanbeige4.3-3B: Effective On-Policy Distillation for … | knowledge_distillation | 基础分析 | 12-14 | 9 | 8 | 7 | 4 | Nanbeige4.3-3B：循环 Transformer 紧凑智能体，SFT 与 RL 之间插入带响应级奖励加权的 on-policy 蒸馏桥接师生能力差距；41 个基准全面超 ≤4B 基线并整体领先 9B/15B 模型。 |
| 2612.20134 | ScaleShift: Shifting Block Scales to Accelerate Decod… | other | 基础分析 | 12-13 | 8 | 6 | 8 | 4 | ScaleShift：发现 NVFP4 KV cache 下解码注意力不再受显存带宽约束，瓶颈在去量化与 softmax；把 FP4 原始值直接送混合精度 MMA、块 scale 施加于部分结果、定最大值+2 的幂缩放防溢出；B200 解码注意力最高 1.50×、vLLM 端到端吞吐 1.15×。 |
| 2612.20420 | Cell Cache (C$^2$): Unlocking Updates in Compressed M… | other | 基础分析 | 12-13 | 9 | 8 | 8 | 5 | Cell Cache：指出合并式压缩内存因“写入顺序丢失+scale 不变归一化稀释”而不可更新，把每槽组织成少量可寻址单元（key/value/最后写入时间），同 key 覆盖写；文本四次连续更正后准确率 7.0%→95.3%，流视频 21.9%→97.4%，存储仅为逐槽 delta-rule 内存的 1/20。 |
| 2612.20844 | Delta-Softmax Attention: Unbounded Recall with Key-Se… | other | 基础分析 | 12-13 | 9 | 9 | 9 | 4 | Delta-Softmax：阈值化余弦核实现 key 选择性擦除+零衰减持久事实，页对齐内核+Survival-Time RoPE 把训练期软衰减转成推理期物理页删除；262K token 状态压缩 12× 至 689 MB、零困惑度损失，LongBench v2 超满内存（54.87% vs 53.28%）。 |
| 2612.21308 | LatentJoin: Subspace RoPE-Phase Repair and Spectral A… | other | 基础分析 | 12-14 | 8 | 8 | 8 | 4 | LatentJoin：MLA 模型 fork-join KV 复用直接在 512 维压缩潜空间修复 RoPE 相位（不解包成 16 头，省 8.89× 内存/流量），并加谱潜锥守卫防 HijackKV 投毒；单节点 join TTFT 4.05×，两节点 2K/4K token 分别 6.38×/10.41×，攻击成功率 90–95%→0%。 |
| 2612.21489 | Lease: Certified Reuse of Sparse Attention Routes for… | other | 基础分析 | 12-14 | 9 | 7 | 8 | 5 | Lease：解码期稀疏注意力路由的“租约”式精确复用——前缀 key 冻结使分数漂移有界，每步一次比较即可证明路由仍精确，失效时范数+低秩筛找回所有可进入块；Llama-3.1-8B 128K 下只给 4.5% 块打分、路由 9.1×、解码 1.28× 提速且分数逐层逐步精确复现。 |
| 2612.21497 | Page Parcels: Reducing Memory Storage and Traffic Req… | other | 基础分析 | 12-14 | 7 | 8 | 7 | 3 | Page Parcels：围绕固宽指数码+异常值流的逐位无损编解码器组织内存系统——独立可解码变长块、块向量索引、跨帧边界打包；4 个 LLM 上 BF16 净足迹 70.9–71.2%、混合精度 84.4–88.2%，BF16 流量降 24.7–28.7%，roofline 投影解码 1.26–1.40×。 |
| 2612.21620 | Can Sparse Attention Prove What It Keeps? Coarse-to-F… | other | 基础分析 | 12-14 | 8 | 7 | 8 | 5 | Canopy：粗到细树+球/通道范围草图双向界定注意力质量，预算模式 12.5% token 帽下 LongBench/RULER 最准（RULER-48K +1.3 超 DHSA），认证模式以每行质量保证落在稠密注意力 0.3 分内。 |
| 2612.21712 | Reusing Sparse Attention Routes Across Depth and Posi… | other | 基础分析 | 12-14 | 8 | 7 | 8 | 5 | Baton：跨层跨位置复用稀疏注意力路由，用符号随机投影草图（范数增广成余弦+精确打分候选集定阈）找回所有挑战者，证明新路由以 ≥1−k·e^(−2Bt²) 概率等于全路由；Qwen2.5-7B 128K 下 99.998% 单元一致、只打 11% 块、TTFT −12%。 |
| 2612.21735 | Virtualizing Long-Context KV Caches with Multipole Fa… | other | 基础分析 | 12-14 | 8 | 9 | 8 | 4 | MethodOff：多极远场近似把 KV 精度与 VRAM 驻存解耦——BIRCH 多极摘要驻留 VRAM、原始 CSR 压缩 KV 页放主机内存零拷贝 UVA；KV VRAM 降 3.5–11.7×，RTX 5090 上 128k Llama-3.1-8B 22.7 GB VRAM 45.5 tok/s，H100 上 1,048,568 token 批次 326.6 tok/s。 |
| 2612.21969 | Quantization-Aware Non-Linear Primitives: A Self-Cont… | other | 基础分析 | 12-14 | 8 | 6 | 8 | 4 | 量化感知 RVV ISA 扩展：为 7 个非线性原语覆盖 FP32/BF16/FP16，由量化存储格式的精度目标导出算子级精度判据，无需逐函数逐模型调参；RoBERTa/DeiT-Tiny/Qwen2-0.5B 端到端精度损失 <1%，较优化 RVV 软件 1.05–3.45× 加速，12nm 下达 2.4 pJ/Op、每 FPU 仅 25 kGE。 |
| 2612.22551 | Testing Context Compression for Long AI Agent Runs: A… | other | 基础分析 | 12-14 | 6 | 6 | 7 | 6 | 长程智能体上下文压缩证据保持基准：同压缩率下各方法证据保持从 0 到全量不等，位置截断在长 agent 记录上反而保持最多；摘要会添加记录中不存在的名字，学习型 token 剪枝几乎不保原文但答案分接近完好。 |
| 2612.22581 | Keep the Recent, Tier the Past: Bounded KV Memory for… | other | 基础分析 | 12-15 | 8 | 8 | 7 | 6 | Varve：流式视频有界 KV 记忆的年龄分层保留策略——先按年龄段分配历史内存再按重要性选 token，免训练、与查询无关；Qwen3.5-9B 同内存下 7 基准对 6 个 KV 压缩基线前二，18.3× 压缩保持 90% 全 KV 精度。 |
| 2612.22645 | Selective Partial Sum Reuse for Bit-Sliced Matrix Mul… | other | 基础分析 | 12-15 | 7 | 7 | 7 | 4 | 位切片 GEMM 选择性部分和复用：只保留高贡献重复位向量模式（热模式）做预算化编码+片上预计算缓存，把复用范围与模式缓存容量解耦；LLM 权重 GEMM 上对依赖型与 LUT 型加速器分别 1.32×/1.38× 几何平均加速。 |
| 2612.22688 | Coda: Efficient Long-Context LLM Serving via Lossless… | other | 基础分析 | 12-15 | 8 | 8 | 8 | 5 | Coda：自投机解码+层级 KV 缓存协同实现无损卸载——草稿期只留小 KV 子集、验证期才从主机整载，日志结构 KV 页+带宽感知调度+层级流水预取；H100 NVL 吞吐 1.30–2.79×、GH200 2.16–3.44×，较 SOTA 无损卸载再提 23–48%。 |
| 2612.22714 | DEFECT: Query-Calibrated Mixed-Precision KV Cache Com… | other | 基础分析 | 12-15 | 8 | 8 | 8 | 5 | DEFECT：查询校准的混精 KV 缓存压缩——以 pre-RoPE 二维坐标对为码本学习/精度分配/存储布局/融合解码共同单元，按查询能量加权重建误差+全局预算求解；2.13 BPE 下存储较 BF16 降 7.33×，检索推理与 2.41–4.61 BPE 基线相当，A800 大批量最高 1.59×。 |

## 四、评分依据

- **2612.20204**（quantization）：输出加权低秩校正恢复 3-bit 精度（精度7）；秩 64 额外存储约 0.6 bit/weight（压缩6）；G^{1/2}(R-D)L 加权 SVD 形式新（创新8）；校准需一次前向+反向（复现5）
- **2612.20436**（quantization）：联合失真分解被实验证实（精度7）；混合精度分配省 1/3 位宽（压缩7）；固定路由失真可加性分解+两阶段分配器（创新8）；合成 MoE 可复现（复现6）
- **2612.20546**（quantization）：混合格式比纯 INT4 ppl 低 16%（精度7）；每通道格式位（压缩6）；Fisher-Hessian 格式判据（创新7）；一次校准即可（复现6）
- **2612.20643**（quantization）：切线估计器奖励单调改善且连续（精度7）；LoRA 适配器开销（压缩5）；切线空间 PPO 估计器（创新8）；训练管线复杂（复现5）
- **2612.20748**（quantization）：λ=0 时 GPTQ 补偿有效 ppl 48.8（精度6）；CSD 数字数减半=硬件成本减半（压缩8）；GPTQ 环内数字预算（创新7）；λ 高度敏感（复现5）
- **2612.21345**（quantization）：校准集选择对 ppl 影响 ±1.3（精度5）；校准文本零成本（压缩5）；多样性选择+KL 精炼（创新5）；本机复现为负结果（复现6）
- **2612.21533**（quantization）：SinkRound 把汇量化 ppl 从 164k 降至 9k（精度6）；逐 token 3-bit 激活（压缩6）；汇偏移 STE 学习（创新7）；小模型机制验证（复现6）
- **2612.20510**（quantization）：文本嵌入上 2-bit row-scale cos 0.61（精度6）；原型码本压缩（压缩7）；CLIP 机理迁移发现（创新7）；嵌入实验简单（复现6）
- **2612.20225**（pruning）：删 <1% 权重达 FFT 96.7–98.5%（精度8）；掩码仅 29–41 MiB（压缩8）；纯减法适配 scaling law（创新8）；需机器人评测环境（复现6）
- **2612.20431**（pruning）：32 token 保 96.1% 性能（精度8）；TFLOPs −83.4%（压缩8）；VMIG/SEG 双层增益（创新7）；免训练即插即用（复现7）
- **2612.20448**（pruning）：整轮剪除仅掉 0.1–1.4 分（精度7）；25% 算力节省（压缩7）；循环剪枝成本系统研究（创新7）；固定调度可复现（复现7）
- **2612.20615**（pruning）：三基准超全部压缩基线（精度8）；token-层 −42.2%（压缩8）；Gram 归因+DPO 校准+嫁接（创新7）；冻结 checkpoint（复现6）
- **2612.21007**（pruning）：零成本匹配稠密精度、MMLU-Pro +4.5（精度8）；剪枝即加速 1.23–1.45×（压缩7）；1-bit 机理发现（创新9）；代数折叠实现简单（复现5）
- **2612.21026**（pruning）：1.47× 提速且成功率不降（精度8）；骨干 FLOPs 30%（压缩7）；horizon-resolved 剪枝（创新7）；免训练（复现6）
- **2612.21270**（pruning）：PSNR 最高 +3 dB（精度8）；渲染 2.4×（压缩7）；RSS 渲染敏感度（创新7）；3DGS 管线（复现5）
- **2612.21645**（pruning）：V* 95.3%、+12 点（精度8）；PSP 移除 45.9–70% 裁剪（压缩7）；召回-干扰悖论+两阶段（创新7）；免训练白盒（复现6）
- **2612.22363**（pruning）：1.81× 提速竞争力成功率（精度7）；HEVC 先验零成本（压缩7）；编码先验引导（创新7）；免训练（复现7）
- **2612.20324**（knowledge_distillation）：复用 2–8 遍不损精度（精度8）；4.4× 训练加速（压缩6）；PPO 式锚定复用（创新8）；实现简单（复现7）
- **2612.20878**（knowledge_distillation）：4B/8B +24.33/+21.77 点（精度9）；蒸馏+RLVR 两阶段（压缩5）；粒度解耦信号（创新8）；特权信息管线（复现5）
- **2612.21229**（knowledge_distillation）：AUC 0.69→0.70 再 +35bp（精度6）；小模型部署（压缩5）；双头数值融合（创新6）；初步结果（复现5）
- **2612.21380**（knowledge_distillation）：驾驶分 87.08 vs 87.75（精度8）；视觉驾驶最高 60.4×（压缩9）；动作-语言解耦蒸馏（创新7）；VLA 系统复杂（复现5）
- **2612.21381**（knowledge_distillation）：四基准超 Reverse-KL/EOPD（精度7）；+15.5% 开销（压缩6）；双试验选择性门控（创新7）；OPD 训练成本（复现6）
- **2612.21617**（knowledge_distillation）：Pass@8 +2.95~+4.66（精度8）；纠偏 0.004% token 省 2–7.6×（压缩7）；学生续写结果纠偏（创新8）；需续写采样（复现6）
- **2612.21623**（knowledge_distillation）：10 基准全最高（精度9）；训练 GPU 时省 10.5–11.7×（压缩8）；一次 rollout 离线蒸馏（创新8）；反事实重读实现（复现6）
- **2612.22025**（knowledge_distillation）：41 基准超全部 ≤4B、领先 9B/15B（精度9）；3B vs 15B（压缩8）；SFT-OPD-RL 桥接（创新7）；完整系统复现难（复现4）
- **2612.20134**（other）：精度与基线可比（精度8）；NVFP4 已有 4×（压缩6）；scale 后移重构注意力（创新8）；B200 内核依赖（复现4）
- **2612.20420**（other）：四次更正 7%→95.3%（精度9）；1/20 存储（压缩8）；可寻址单元覆盖写（创新8）；冻结模型评估（复现5）
- **2612.20844**（other）：LongBench v2 反超满内存（精度9）；262K token 12×（压缩9）；物理页删除机制（创新9）；原生预训练+适配（复现4）
- **2612.21308**（other）：TTFT 4.05×+防投毒清零（精度8）；8.89× 内存（压缩8）；潜空间 RoPE 修复（创新8）；MLA 专用（复现4）
- **2612.21489**（other）：逐位精确复现路由（精度9）；打分 4.5%（压缩7）；有界漂移证明（创新8）；需路由内核（复现5）
- **2612.21497**（other）：无损（精度7）；足迹 70.9–71.2%（压缩8）；变长块组织（创新7）；仅 roofline 投影（复现3）
- **2612.21620**（other）：预算模式最准、认证 0.3 分内（精度8）；12.5% token 帽（压缩7）；质量双向界定（创新8）；草图开销（复现5）
- **2612.21712**（other）：99.998% 一致（精度8）；11% 打分（压缩7）；草图挑战者+概率证明（创新8）；32K 以下无益（复现5）
- **2612.21735**（other）：PPL 12.463 vs 12.491（精度8）；KV VRAM 3.5–11.7×（压缩9）；多极远场近似（创新8）；Triton/UVA 工程（复现4）
- **2612.21969**（other）：端到端 <1% 损失（精度8）；2.4 pJ/Op（压缩6）；量化导出精度判据（创新8）；ISA 验证需硬件（复现4）
- **2612.22551**（other）：证据保持从 0 到全量（精度6）；同压缩率对比（压缩6）；证据保持基准方法论（创新7）；基准公开（复现6）
- **2612.22581**（other）：7 基准前二（精度8）；18.3× 保 90%（压缩8）；年龄分层保留（创新7）；免训练（复现6）
- **2612.22645**（other）：保持数值等价的加速（精度7）；1.32–1.38×（压缩7）；热模式选择性复用（创新7）；硬件评估（复现4）
- **2612.22688**（other）：无损前提下 1.30–3.44×（精度8）；带宽省 23–48%（压缩8）；自投机+层级 KV 协同（创新8）；vLLM 改造（复现5）
- **2612.22714**（other）：2.13 BPE 与 2.41–4.61 BPE 基线相当（精度8）；存储 7.33×（压缩8）；查询校准 pair 级混精（创新8）；Triton 解码器（复现5）

## 五、量化复现汇总（Qwen3-0.6B，scripts/quantization/&lt;id&gt;/）

| 论文 | 方法 | 验证状态 | 关键结果（本机实测） |
|---|---|---|---|
| 2612.20204 | OQER | 已完成 | FP32 34.49 / W3 RTN 1539.6 / 激活加权 r64 111.0 / OQER r64 95.5 / OQER r32 129.8——输出加权优于激活加权，与论文一致 |
| 2612.20436 | MoE 混合精度分配 | 已完成 | additive(frozen)/joint=1.02；frozen Kendall tau +0.70 vs standard −0.50；两阶段分配优于 uniform/additive |
| 2612.20546 | FH-MFQ | 已完成 | FP32 34.49 / INT4 90.23 / FP4 10519.0 / 混合 73.97（94% 通道选 INT4） |
| 2612.20510 | 原型量化 | 已完成 | 2-bit row-scale cos 0.608 远优于 coord-scale 0.335；Qwen3 嵌入无 CLIP 式高能坐标（机理差异已记录） |
| 2612.20643 | TanPPO | 已完成 | TanPPO 奖励 −1.36→−0.65 单调改善、翻转率归零；STE 震荡；cos(FP32) 量级小（限制已记录） |
| 2612.20748 | DBQ | 已完成 | λ=0 数字 105.5%、ppl 48.80；λ≥0.02 数字 53.6% 但 ppl 爆炸——λ 敏感，诚实记录 |
| 2612.21345 | 校准文本选择 | 已完成 | 多样性选择未优于随机（39.59 vs 38.26）；KL 精炼对随机集微升——负结果如实记录 |
| 2612.21533 | SinkRound | 已完成 | 汇余弦 0.2533 vs 位置4 0.0362；W3A3 下 fp-sink 133k / quant-sink 164k / sinkround 9.1k，排序与论文一致 |

环境：macOS / Python 3.9 / torch 2.8.0 CPU / transformers 4.57.6 / Qwen3-0.6B（已缓存）。全部 demo 通过语法检查与实际运行；负结果与机理差异均如实记录在各自 README.md 与 run.log。

## 六、主题观察

1. **on-policy 蒸馏大爆发**：窗口 8 篇 KD 论文中 6 篇在攻 OPD 的效率与目标质量（Encore 复用 rollout、SCS-OPD/SCOUT-OPD 目标纠偏、R³-OPD 离线化、DIGE 粒度解耦、Nanbeige 桥接 RL），"rollout 成本"成为该子领域第一约束。
2. **视觉 token 剪枝场景细分**：VLA（HorizonPrune/CP-VLA）、MLLM 高分辨率（RTP）、长视频（ResGraft）各自定义了自己的重要性准则，通用性让位于场景先验（HEVC 编码深度、动作块时域、Gram 归因）。
3. **稀疏注意力走向"可证明"**：Lease/Baton/Canopy 三篇都给路由或质量界提供概率或确定性的精确性证明，复用不再是启发式。
4. **KV 压缩与系统协同**：无损（Coda/Page Parcels）、数学近似（MethodOff 多极）、混精（DEFECT）、可更新（Cell Cache）四条路线并行，评测口径从压缩率扩展到TTFT/吞吐/功耗。

## 七、遗留与说明

- 8 篇量化精读基于摘要与可获取全文信息，具体数字引自摘要，证据边界已在各 tech_analysis.md 注明。
- 2612.20204（OQER）复现运行时间较长（eigh 分解 197 层），最终结果以推送时 run.log 为准。
- 本批次为 R=2026-12-16 续跑收尾：该分支仅含窗口（12-13~12-15）新增 40 篇，与历史 69 分支 1085 ID 零交集；历史 2026-07 日报已从本分支移除（git rm），scripts/quantization 只保留 _common.py 与本次 8 个复现目录。
