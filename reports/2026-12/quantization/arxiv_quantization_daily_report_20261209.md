# arXiv 模型压缩日报 2026-12-09（第 10 期）

- **运行日 R**: 2026-12-10（Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-07 ~ 2026-12-09（日报主日期 R-1 = 2026-12-09）
- **分支**: feature/arxiv-daily-2026-12-10（严格基于 origin/main）
- **分析级别新规（本期起）**: 仅 quantization 类别做六节深度精读；pruning / knowledge_distillation / other 一律三节基础分析（核心速览 / 方法要点 / 关键结果与一句话评价）。
- **范围**: 模型压缩 = 量化 / 剪枝与稀疏 / 知识蒸馏 / KV cache·token 压缩 / 低比特与极限压缩 / 参数高效与循环架构 / 压缩感知加速等

## 一、检索与去重审计

- **数据源**: arXiv 官方 HTML 分类页（非 API），完整扫描 cs.LG / cs.CL / cs.CV 的 `/list/<cat>/new` 与 `/list/<cat>/recent`，并额外完整扫描 cs.AI / cs.AR 降低漏检；每条候选经 `/abs/<id>` 的 Submission history 以 v1 真实提交时间归入窗口日（公告日期不替代 submittedDate）。
- **覆盖证据（运行时所抓，00:12 Beijing）**: recent 全量页含 Mon 7 Dec / Tue 8 Dec / Wed 9 Dec / Fri 4 Dec / Thu 3 Dec 五个公告组；`/new` 当日锚点：cs.LG 458 / cs.CL 188 / cs.CV 339 / cs.AI 474 / cs.AR 23。窗口内可用组 = Tue 8 Dec（v1 UTC 12-07）+ Wed 9 Dec（v1 UTC 12-08）；**v1=2026-12-09 的论文属 Thu 10 Dec 公告组，截至运行时未上线**，本日报对 12-09 记"未检出"，后续运行将经三天窗口自动回查。Mon 7 Dec 组的窗口内切片（v1 UTC 12-06 16:00 后）已核验为零新增（人工补录的 22 条 v1 均为 12-03~12-04 或 11 月）。
- **逐日 v1 提交归属（窗口内语义相关候选 85 篇）**: 2026-12-07（v1 UTC，本地同日）33 篇历史已分析 + 若干新增；2026-12-08 新增主体；2026-12-09 截至运行时未检出。本期新增 52 篇全部 v1 提交于 2026-12-07/12-08，归档 `papers/2026-12/`。
- **历史去重**: 扫描远端 `origin/feature/arxiv-daily-*` 共 **65** 个历史日更分支，从 `papers/**/<arxiv_id>/tech_analysis.md` 提取规范化 ID（去 vN 后缀）得 **949** 个历史已分析 ID（metadata 交叉核验，仅认真实 tech_analysis.md）。窗口候选池 315 条 → v1 归属窗口 166 条 → 语义复核相关 85 条，其中 **33 条与历史 949 ID 重叠被排除**、**52 条为本期新增**；最终集合与历史 ID 交集为 ∅（程序化核验）。
- **口径说明**: 166（窗口内全部候选）− 81（语义不相关）= 85（窗口相关）；85 − 33（历史重复）= 52（本期新增）。81 篇被排除候选为聚类/检测/通用高效推理等边界外主题，逐篇经标题+摘要语义复核。

## 二、完整论文表（52 篇，按分类排序）

> 评分 1–10（10 最优）。「分析」列：精读 = 六节深度分析；基础 = 三节基础分析。「压缩」轴对非压缩目标论文（纯蒸馏/诊断/系统）按其所服务之压缩语义打分。

| arXiv ID | 标题 | 分类 | 分析 | v1 提交 | 一句话结论 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|---|
| 2612.11878 | PRQ: Vector Quantization with Pseudo-Random Implicit Codebooks | 量化 | 精读 | 2026-12-07 | 权重向量只存 LCG 种子、解码直通 FP4 tensor core；证明 2d 维随机码本同比特率优于任何 d 维结构化码本，1-bit PRQ 经 QAD 登精度-体积帕累托前沿，GEMM 加速 3.7×、端到端比 NVFP4 高 20–38% | 8 | 10 | 9 | 5 |
| 2612.11997 | How Compression Breaks Long Chain-of-Thought Reasoning | 量化 | 精读 | 2026-12-07 | 84 组合诊断：3-bit 或 50% 稀疏使不终止在 48/49 组合显著上升；剪枝/未校准 3-bit 死于 token 周期循环（加倍预算仅多解 1%）、GPTQ 3-bit 死于漂移；检测器省 29–64% token；实用阈值：长推理 4-bit 校准是地板、3-bit 不可用 | 9 | 5 | 9 | 8 |
| 2612.12468 | Certunda: Certified Rounding for Bit-Identical LLM Inference Across Independent Implementations | 量化 | 精读 | 2026-12-08 | "每个存储值=精确结果一次舍入"规范替代固定执行顺序：任意合规实现必然逐比特一致；硬件验证误差界下仅 2–8% 线性层需重算，Llama-3.1-8B 跨 H100/MI300X 全模型一致，认证开销 1.6–2.2× | 8 | 7 | 9 | 6 |
| 2612.12491 | RAPS: Risk-Adaptive Probing for Early-Stopping Test-Time Inference on Quantized LLMs | 量化 | 精读 | 2026-12-08 | 量化推理中插入短答案探针，风险估计器（末 token hidden 线性读出 + 长度折减）自适应定间隔，两探针一致即停：4 个 GPTQ W4A4 模型 6 基准平均 +14.61pp、token −50.8%（含探针开销），27B 实测加速 1.20–3.61× | 9 | 8 | 8 | 6 |
| 2612.12635 | Diagnosing and Fixing Overthinking in Quantized Reasoning Models | 量化 | 精读 | 2026-12-08 | 量化压低"思考终止符"选择边界概率致思考变长；免训练配方"思考预算+防重复提示"使思考长度 −24~43%、解码加速 1.31–1.77× 且精度持平或升 | 8 | 8 | 7 | 8 |
| 2612.12957 | QScientist: Agent-Driven Discovery of Quantization Schemes for LLM Deployment | 量化 | 精读 | 2026-12-08 | 量化方案设计形式化为约束优化（实测加速 max s.t. 质量/TTFT/显存），agent 约 4 小时探索组件级联合设计空间：RTX PRO 6000 比 MACaQ 快 1.26×、H200+vLLM 比 NVFP4 快 1.23× | 8 | 8 | 8 | 5 |
| 2612.13017 | TAPS: Training-Free Accuracy Scheduling for FP4 Attention in Video Diffusion Transformers | 量化 | 精读 | 2026-12-08 | 视频 DiT FP4 attention 免训练精度调度：anchor=全 FP4+去噪首尾 BF16，只在中间区间按"终端误差"选址升级 8-bit；TAPS-Plus 恢复 77.0% VBench Avg5 差距，调度可迁移 14B，HunyuanVideo 独立构建 Avg5 0.7707→0.7832 | 8 | 9 | 8 | 6 |
| 2612.13263 | VoxNexus-MT-0.6B: A 631M-Parameter Multilingual Translation Model with SPT1 Sparse-Pair Ternary Quantization | 量化 | 精读 | 2026-12-08 | T5Gemma2-1B 剪枝适配（编 26→22/解 26→9/词表 262144→150000）+恢复训练+QAT：Q4_0 346 MiB、SPT1（MLP 权重 1.016 bit）159.99 MiB；手机单线程 SPT1 SDK 115.49 tok/s（Q4_0 97.77），体积−速度−内存三轴诚实报告 | 7 | 10 | 8 | 4 |
| 2612.12170 | BLADE: Block-Level Adaptive Mask Discovery with Error Compensation | 剪枝 | 基础 | 2026-12-08 | 全模型 N:M 掩码学习拆解为块级局部求解（对稠密输出训练、上游误差被吸收），2:4 追平 MaskLLM 且显存省 26×/GPU 小时省 49×；4:8 三模型全最佳（+2.0–3.5pp），其 4:8 超 MaskLLM 2:4 | 8 | 9 | 8 | 6 |
| 2612.12340 | Residual-Aware Sparsification and Pruning: Protecting Principal Subspaces During Sparsification or Pruning | 剪枝 | 基础 | 2026-12-08 | W=Lr+Rr 分解、掩码只稀疏残差，误差由残差奇异值尾部显式界定；50% 稀疏下比 GRIFFIN/WANDA/TEAL 最高 +7.33/+7.93/+2.10 分，配套 kernel H100 降延迟 40–46%，Gemma 2 9B 反超稠密 | 8 | 8 | 8 | 7 |
| 2612.12571 | Query-Aware Layer Pruning for On-Device Video VLMs | 剪枝 | 基础 | 2026-12-08 | 查询感知可恢复性 ρq 选层块+自蒸馏恢复：Qwen3-VL-4B 28 层提速 1.28× 保留 MMBench-Video 91%；关键警示——恢复训练只恢复流畅性不恢复查询依赖，剪前损伤排序会反转 | 7 | 7 | 7 | 6 |
| 2612.12939 | Beyond the Calibration Window: Memory-Length-Aware State Pruning for Linear Attention | 剪枝 | 基础 | 2026-12-08 | Fisher 重要性在有限校准窗内低估长记忆 head；Corrected Fisher 用记忆长度+截断模型修正：Gated DeltaNet 1.3B 仅 2K 校准达 32K 窗检索水平，30% 保留率 A100 加速 2.03×，修正可迁移循环状态量化 | 8 | 8 | 8 | 7 |
| 2612.13312 | Mathematics as a Search Space: Discovering Algorithms for Visual Token Reduction | 剪枝 | 基础 | 2026-12-08 | AI-Math-AI 以"数学表述×数学工具"因子化搜索空间让 LLM 发现 token 选择器：同预算比最强变异基线 +9.1pp；5% 预算下比最强基线平均保留率最高 +11.1pp，零重调迁移 InternVL3.5-4B/SAIL-VL-2B | 7 | 7 | 9 | 5 |
| 2612.13386 | Watch Your Norms: On Test-Time Expert Reduction in Multilingual MoEs | 剪枝 | 基础 | 2026-12-08 | 首个 3 MoE×100 语言×5 任务的 top-k 缩减研究：75% 保留内优雅退化、低 k 崩溃且扩大多语言差距；根因为幸存专家重归一化 norm overshoot，两个免训练零延迟修正显著改善 | 7 | 7 | 8 | 7 |
| 2612.10449 | Teaching through Trajectories: Shaping Student Reasoning with On-Policy Distillation | 蒸馏 | 基础 | 2026-12-07 | OPD 中默认学生 rollout 练习机会有限；Concise prompting/Visual Recall/DGS 三策略塑形轨迹（引出行为+暴露上下文双角色），RollCraft 框架跨文本/视觉基准、多教师、多蒸馏方案一致提升 | 7 | 4 | 7 | 6 |
| 2612.10571 | Factor Forcing: Distillation Beyond Teacher Matching for Streaming Talking Avatars | 蒸馏 | 基础 | 2026-12-07 | 教师匹配不保证唇同步/身份保持；Latent Factor Proxies 从 latent 直接近似像素空间任务表征免 VAE 解码：1.3B 任务保真超 14B 教师、帧感知质量更优，每帧延迟 <1/10 | 8 | 6 | 7 | 5 |
| 2612.10616 | JoyInside-Perception-VL: Two-Stage Predictive-Encoder Self-Distillation for Codec-Based Video-Language Models | 蒸馏 | 基础 | 2026-12-07 | 参考帧原生 token+预测帧紧凑残差 token；冻结骨干两阶段自蒸馏只训 P-tokenizer：9 基准中 7 个与教师差距 ≤1pp，视觉 token −84.23%，同预算超最强压缩基线 3.04pp | 8 | 9 | 7 | 5 |
| 2612.10638 | Student-Aware Distillation for Retrieval-Augmented Generation via Joint Fine-Tuning | 蒸馏 | 基础 | 2026-12-07 | RAG 蒸馏忽视检索-生成交互：联合蒸馏让学生与检索器同时可训，检索器适配学生生成行为；优于纯蒸馏、跨源 QA 泛化、困惑度显著改善 | 7 | 4 | 6 | 6 |
| 2612.10663 | Asymmetric Temporal Modulation Distillation for Streaming Multi-Frame Infrared Small Target Detection | 蒸馏 | 基础 | 2026-12-07 | 窗口教师与流式学生经时序 scale-shift 系数功能对齐蒸馏：学生参数 −73.4%、GFLOPs −75.7%、吞吐最高 5.1×、峰值内存低 4.4–8.3×，三 MIRST 基准保持竞争力 | 8 | 9 | 7 | 5 |
| 2612.10844 | IPD: Iterative-Prompt Distillation for Online Domain Adaptation | 蒸馏 | 基础 | 2026-12-07 | 演化引导状态+选择性教师调用+三项 KL 蒸馏进 LoRA，部署零提示开销：Qwen3-0.6B 10 目标 9 分钟 37.17%→49.30%，比 GRPO 快 2.01× 且更准，可扩 4B/9B | 7 | 7 | 7 | 7 |
| 2612.10977 | Hands-on Policy Distillation for Diffusion | 蒸馏 | 基础 | 2026-12-07 | 跨空间长轨迹蒸馏的 Additive Jump Backpropagation：稀疏 rollout 步有界误差近似+独立局部梯度；22B→1.3B 有效迁移，预训练 +9 GPU 小时 GenEval 37.73%→66.55%（10× 算力常规预训练无效） | 8 | 5 | 8 | 4 |
| 2612.11691 | Imitation Imports a Teacher's Mistakes; Selection Entrenches the Student's Own | 蒸馏 | 基础 | 2026-12-07 | 以教师错误为示踪剂证明：蒸馏以权重 1−p 进口学生从未犯的错，选择机制不能进口、只固化共有错并阻断纠正；审计"部分同意区"标签可移除 79% 额外错误（分歧区仅 21%） | 7 | 3 | 9 | 7 |
| 2612.12060 | CrossWave enables reduced-sensing microscopy through cross-wavelength knowledge distillation | 蒸馏 | 基础 | 2026-12-07 | 光谱冗余转为训练期监督：预测+特征级跨波长蒸馏，555 nm 单波长学生恢复多光谱融合 MAE 改进的 83%；DAPI 单通道虚拟 H&E 质量提升 | 7 | 7 | 6 | 5 |
| 2612.12152 | BasisFlow: Accelerating Flow Matching Model via Global Temporal-Basis Distillation | 蒸馏 | 基础 | 2026-12-07 | 教师速度残差存在跨样本低秩时序结构：uncentered temporal PCA 提取全局基，学生预测轨迹系数+多区间方程损失+对抗监督；LAION-Aesthetic/COCO 2014 与 SOTA 可比且推理更快 | 7 | 6 | 8 | 5 |
| 2612.12385 | LoopDistill: Student-Aware Knowledge Distillation for Looped Language Models | 蒸馏 | 基础 | 2026-12-08 | 循环模型不同深度 readout 产生不同推理轨迹：深度特定监督+final-loop 锚定梯度对齐；5 基准双教师均最高均值（较最强基线 +12.7/+3.5pp） | 8 | 5 | 8 | 5 |
| 2612.12549 | WaDi: Weight Direction-aware Distillation for Few-step Visual Generation | 蒸馏 | 基础 | 2026-12-08 | 权重变化方向主导且低秩：LoRaD 角度矩阵低秩旋转适配器+VSD；一步图像 COCO SOTA FID 仅训 10% 参数，四步视频 Wan2.1 双设置 SOTA（20% 参数），扩展 33B MiniMax-H3 VideoGen-Eval 最高 | 9 | 6 | 8 | 5 |
| 2612.12553 | Match While Alive: A Survival View of On-Policy Trajectory Distillation | 蒸馏 | 基础 | 2026-12-08 | 把 OPD 建模为生存问题：Cox 比例风险（前缀深度基线+师生偏差）得轨迹特定生存权重；六单教师对平均 +1.43、4B 学生四数学基准 +2.13，权重与独立可恢复性测量一致 | 7 | 4 | 8 | 6 |
| 2612.12649 | RADI: Reasoning Anchor Guided Implicit Chain-of-Thought Distillation for Conversational Stance Detection | 蒸馏 | 基础 | 2026-12-08 | 三阶段结构化 CoT 教师+四推理锚点 hidden 与渐进更深学生层对齐：MT-CSD/C-MTCSD 超基线，跨目标有竞争力，推理期零 CoT 生成开销 | 7 | 6 | 7 | 6 |
| 2612.12969 | SP-OPD: Safety-Preserving On-Policy Distillation via Gradient-Guided Token Masking | 蒸馏 | 基础 | 2026-12-08 | OPD 在良性数据上也致安全退化：安全参考目标给 token 级 KL 打局部风险分，预算内选择性掩码冲突项；多域多方法缓解退化且保住下游收益 | 7 | 4 | 7 | 5 |
| 2612.13337 | Learning Generalist CT Representations through Heterogeneous Multi-Model Distillation | 蒸馏 | 基础 | 2026-12-08 | MOSAIC 多教师特征蒸馏+I-JEPA 掩码预测、分辨度灵活：~1.5M CT 切片在 VQA/分类/分割/配准/生存预测一致超过或持平各位教师 | 8 | 6 | 7 | 4 |
| 2612.13544 | Recovery, Transfer and Forgetting with On-Policy Distillation | 蒸馏 | 基础 | 2026-12-08 | OPD 继承机制实证：蒸馏域恢复 >95%、未见域显著部分迁移、无系统遗忘；恢复早达、迁移随步数增长、长训不遗忘——OPD 可安全扩展 | 8 | 3 | 8 | 7 |
| 2612.11667 | SWELL: Distilling LLM Judgment of Corporate Disclosure into Persistent Equity Characteristics | 蒸馏 | 基础 | 2026-12-07 | 小样本 LLM 判断蒸馏成冻结 embedding 轻量分类器全语料传播：15/16 意图最接近穷举 LLM 阅读，61/67 意图超 embedding 检索，半数方差独立于风格/行业因子，2025-12 起生产使用 | 7 | 8 | 7 | 6 |
| 2612.11172 | Q-Filtered Decoding: Tuning LLMs While Retaining Their Strengths | 其他 | 基础 | 2026-12-07 | 解码期按"成功概率阈值"过滤 token：≤0.25% 参数单矩阵估计、基座冻结、吞吐 99.7%；9 对任务成功率 +0.02–0.21 且 17–41% 原本成功生成原样保留（同等成功率基线 7/9 对上 <4%）、过矫正最少 | 8 | 5 | 8 | 7 |
| 2612.11982 | FlashMEM: Bridging Agent Memory and Efficient LLM Inference | 其他 | 基础 | 2026-12-07 | 记忆组织与 serving 协同设计+共享前缀之外的 KV 复用：LoCoMo/LME-S/HaluMem 性能 +10.9/+33.1/+62.3%、推理成本 −93.4/−91.1/−83.2%，TTFT −30.2%、持久 KV −84.6% | 8 | 9 | 8 | 5 |
| 2612.12010 | LAMP: Efficient Online Video Understanding via Read-While-Write KV Cache | 其他 | 基础 | 2026-12-07 | 帧分组增量重算（只重算最新组 KV，早期组全复用）实现读写并发：训练-free 流式记忆 6K 预算 LLM 计算 −4~22×，KV 与 TTFT 有界增长，流式基准一致超训练-free 基线 | 8 | 8 | 7 | 7 |
| 2612.12029 | Rearchitecting the KV Cache for On-CPU LLM Serving | 其他 | 基础 | 2026-12-07 | CPU 上 KV 瓶颈是读速率非大小：命中请求前缀读取共享+INT8 免转换直乘 AMX+读时间感知调度，vLLM on CPU goodput 最高 48.3× | 8 | 9 | 8 | 5 |
| 2612.12081 | Spartan: An IO-Aware Block-Sparse Kernel for Transformer MLP Inference on A100 and H100 | 其他 | 基础 | 2026-12-07 | SwiGLU MLP IO 感知块稀疏 Triton kernel（块连续打包+三算子融合）：50–80% 稀疏下 Qwen3-8B 解码 H100 +21–40%、A100 +33–57%、显存减半；prefill 50% 起胜稠密，等预算下整神经元剪枝仍领先（诚实边界） | 8 | 8 | 7 | 6 |
| 2612.12107 | RecScale: Stack Less, Loop More for Parameter-Efficient Scaling in Sequential Recommendation | 其他 | 基础 | 2026-12-07 | 递归参数共享+深度特定低秩 specialization：有效深度 16 时 2 块×8 循环 encoder 参数 −87.5%、性能损失约 3–4%；specialization 后 HSTU NDCG@10 损失 0.94%、Mamba-2 反 +1.50% | 7 | 9 | 7 | 6 |
| 2612.12167 | Bicameral: Memory-Efficient Transformer via Latent Tensor Rematerialization | 其他 | 基础 | 2026-12-07 | 权重矩阵变为可重算激活（latent code+小生成器按需生成）：2B 模型 10B/40B token 训练困惑度与零样本持平基线，存储参数 −50%、训练内存最高 −48%，与量化正交 | 8 | 9 | 9 | 5 |
| 2612.12221 | Time Flies: Preserving Temporal Information in Video LLMs at Ultra-Low Token Budgets | 其他 | 基础 | 2026-12-07 | 极端预算（1.5–5%）下时序信息最先丢失；39M 参数自监督重建压缩器（6 单 GPU 小时）+TIV/TV 分解：时序基准超次优最高 9.2 分、保留 >96% 时序精度、TTFT 2.4×、prefill FLOPs 2.5% | 8 | 9 | 8 | 6 |
| 2612.12225 | DreamLite2: Efficient On-Device Image Generation and Editing with Hybrid Diffusion Transformer | 其他 | 基础 | 2026-12-08 | 0.39B 混合 DiT 统一生成+编辑：任务路由多教师 OPD 合并双专家+两阶段 4 步蒸馏，iPhone 17 Pro 上 1024×1024 <3 秒，超现有端侧模型 | 8 | 8 | 7 | 4 |
| 2612.12344 | StripeAttn: Continuous Temporal Stripes for Training-Free Sparse Attention in Joint Audio-Video Generation | 其他 | 基础 | 2026-12-08 | 视频 token 注意远处帧集中于自身空间条带；只稀疏视频-视频注意力（音/文保精确）+多模态路由补上下文+零拷贝分页 FA3：MiniMax-H3 端到端 1.767× 且 VBench 总分 80.74→82.21%（16 维 12 升） | 9 | 8 | 8 | 6 |
| 2612.12433 | Expressivity Gains and Frozen-KV Bottlenecks in Looped Transformers | 其他 | 基础 | 2026-12-08 | 循环 Transformer 表达力来自并行跨圈上下文更新；有限精度下冻结未上下文化 KV 使 T 圈 FLT 退化为 T 轮两方通信（k-hop 指针追踪需 ≥k 圈 vs LT ⌈log2(k+1)⌉）；先 LT 圈上下文化再冻结可兼得 | 6 | 5 | 9 | 6 |
| 2612.12434 | RiboLoop: A parameter-efficient and interpretable RNA foundation Model | 其他 | 基础 | 2026-12-08 | 共享层循环的 RNA 基础模型：约 1/260 参数超 Evo 2 40B（31 assay 零样本前二）；逐圈表征追踪显示功能信息前几圈涌现、二级结构渐近——计算过程本身成为分析对象 | 8 | 9 | 7 | 5 |
| 2612.12493 | Recoverable Context Compression for Long-Horizon LLM Agents | 其他 | 基础 | 2026-12-08 | Context Bookmarking 渐进级联按语义代价升序压缩+确定性指针单次 load 精确还原：四长程 agent 基准全面领先最强不可恢复基线，短暂观察类基准优势最大 | 7 | 7 | 7 | 7 |
| 2612.12505 | OmniVol: Cross-Modal Budget Allocation for Omni-LLMs | 其他 | 基础 | 2026-12-08 | 编码前跨模态预算分配：语音优先+AV 共享空间最大音量贪心，模态切分随视频涌现；训练-free、查询无关、可在线因果；三 Omni-LLM 三基准全面超越，预算越紧优势越大 | 7 | 7 | 7 | 7 |
| 2612.12722 | A Tile-Based Sparse Grouped-Query Attention Accelerator for Long-Context LLMs | 其他 | 基础 | 2026-12-08 | THiS tile-major 执行暴露 GQA 跨 head 复用+在线 max 渐进 tile 内剪枝+高位宽 QK 部分和双重复用：较 Sanger 加速 10.91×、能效 17.26× | 7 | 8 | 7 | 3 |
| 2612.13358 | Sparsity for Streaming: Towards Real-Time Video Editing on Minimax-H3 | 其他 | 基础 | 2026-12-08 | F2Edit 目标帧只注意对应源帧+有界目标窗：免 forcing 流式、对长度线性、支持布局编辑；edit-region head 二次加速：流式 2.4 FPS（2×A100）/24 FPS（8×B200），质量可比离线 | 8 | 8 | 7 | 5 |
| 2612.13385 | Scaling Looped Language Models: Regularization and Efficiency in Depth | 其他 | 基础 | 2026-12-08 | 700B MoE 循环验证：expert-tied loop 仅 +0.74% 参数追平 +38% 参数的深度升级；循环自正则（重复轨迹验证损失 −11%）、token 高效（pass +8.5–20.9pp 且 −11~36%） | 8 | 9 | 8 | 4 |
| 2612.13422 | From Unstructured Sparsity to Structured Execution for Sparse-Dense Matrix Multiplication on CPUs | 其他 | 基础 | 2026-12-08 | BRIK：HiBIT 层次位图 tile 暴露局部结构+双执行视图解析式选择器（85.52% 选对）免 autotune：多 CPU 多样负载 1.45–5.53×、压缩率全区间最高 | 7 | 7 | 7 | 6 |
| 2612.13428 | Improving Hybrid Attention for Efficient Autoregressive Video Generation | 其他 | 基础 | 2026-12-08 | VHA 跨帧联合记忆更新（单次线性求解消写入顺序依赖）+DLS 离散层选择（全网络特征对齐捕捉跨层误差复合）+三阶段蒸馏：50% 替换保教师质量，75% 预算 921 帧加速 2.14×、峰值内存 −51.7% | 8 | 8 | 7 | 5 |
| 2612.13518 | OverDrive: Fast and Fresh Serving of Vision-Language Driving Programs on Camera Streams | 其他 | 基础 | 2026-12-08 | 驾驶程序公共描述推导每帧必需计算，离线忠实性搜索+在线新鲜度调度：四程序单帧 1.5–1.9×、超专家 1.20×、超 autotuner 1.41×，新鲜轨迹占比 3%→49–63% | 7 | 6 | 7 | 4 |

## 三、量化论文复现汇总（Qwen3-0.6B，CPU 小规模验证）

8 篇量化论文全部提供 `scripts/quantization/<arxiv_id>/`（README.md + demo.py + run.log），共享工具 `scripts/quantization/_common.py`（模型加载、内置校准/评估语料、RTN/MSE 裁剪量化原语、困惑度评估）。运行环境：`/usr/bin/python3`（torch 2.8.0 + transformers 4.57.6，CPU，模型已缓存）；无 GPU，全部为小规模数值验证，与论文的 GPU kernel 级结果不可直接对比，差异在各 README 中逐条注明。

| arXiv ID | 复现内容 | 验证状态 | 关键数值（CPU 小规模，与论文 GPU 结果不可直接比） |
|---|---|---|---|
| 2612.11878 | LCG 种子展开隐式码本 + toy 高斯源率失真 + 真实权重种子搜索编码 | 已运行 exit=0 | toy 2bit/权重：随机码本 MSE 0.232 vs 标量 RTN 0.248（1.07× 更低失真）；真实权重抽样 0.5/1 bit 相对 L2 ≈65%（LCG 幅值近似，诚实边界）；解析体积 BF16 1148 MiB vs PRQ 1bit 72 MiB |
| 2612.12468 | BF16 顺序敏感性 + 认证舍入 toy 判定 + tiling 不变 softmax | 已运行 exit=0 | BF16 换序不一致 62.3%（换分块 56.8%）；认证舍入 vs FP64 误差 3.3e-07（BF16 为 2.6–3.8e-02、FP32 matmul 2.5e-06）；softmax tiling 概率差 0 |
| 2612.12491 | W4 RTN + 答案探针提前停止（风险自适应间隔） | 已运行 exit=0 | W4 ppl 37.42（Δ+3.59）；**0.6B 无思考模式下负收益**：平均 −30.9% token、探针一致 1/6——论文收益依赖 27B 长思考 |
| 2612.12635 | W4 量化 + 思考预算/防重复提示对比 | 已运行 exit=0 | 重复率 FP32 6.0%→W4 9.2%→+预算 9.0%→+预算+防重复 6.2%（防重复提示有效、预算提示在 0.6B 上无效）；W4 ppl Δ+3.59 |
| 2612.12957 | agent 式量化 recipe 搜索（bit×clip×粒度） | 已运行 exit=0 | Pareto 排序清晰：4bit g128 MSE Δ+7.8 < absmax g128 +24.2 < per-column +38.8/+55.7 < 混 3bit +85.6 << 全 3bit +880~51350（印证 11997 "3-bit 不可用"）；eps=0.5 下无可行配置 |
| 2612.13017 | 思想迁移：FP4 激活层轴消融 + 终端误差选址 vs 随机 | 已运行 exit=0 | 全 FP4 anchor ppl 8.1e4；升级 6 层后终端误差选址恢复 75% vs 随机 86%——0.6B 层轴迁移**未复现**论文选址优势（诚实负结果） |
| 2612.13263 | SPT1 三值配对稀疏 MLP 量化 | 已运行 exit=0 | 每对非零 ≤1 通过单元验证；零比例 50%、1.03 bit/weight；体积 504→142（Q4 g128）→32 MiB；PTQ 无 QAT 困惑度 34.5→1.0e7（编码必须与 QAT 联用，诚实边界） |
| 2612.11997 | RTN 3/4-bit 行为退化诊断 + 循环检测器 | 已运行 exit=0 | **定性复现论文全部核心结论**：3-bit 未校准 8/8 题 token 循环（FP32 仅 1/8）；3-bit MSE 校准循环 88% 但答案可得率 100%→38%（漂移型）；4-bit 校准地板（循环 12%、Δppl +3.59）；检测即截断 96→14 tokens（−85%）且答案可得率保持 100% |

## 四、主题观察

1. **"压缩省下的算力被 test-time 推理吃回去"成为本周量化主线**：12635（终止符概率诊断+免训练修复）、12491（风险探针早停）、11997（行为退化诊断）三篇从诊断、修复、评测三个角度处理同一问题——低比特单 token 加速被长推理稀释。行为级指标（终止概率、循环率、思考长度）应当进入量化评估标配。
2. **极限量化两条路线并进**：权重侧 PRQ（11878，1-bit 随机隐式码本+QAD 蒸馏）与 VoxNexus SPT1（13263，MLP 1.016 bit 三值稀疏+全链路工程），共同指向"1-bit 已接近可用，但代价是蒸馏训练成本或专用 SDK"。
3. **"测量换训练"的免训练调度兴起**：TAPS（13017，终端误差选址）、Corrected Fisher（12939，记忆长度修正 Fisher）、QScientist（12957，实测驱动搜索）都用一次性测量/搜索替代重新训练，是低成本压缩的共同范式。
4. **循环/参数共享架构本周大爆发**：RecScale（12107）、RiboLoop（12434）、MiMiMo（13385，700B）、LoopDistill（12385）、FLT 理论（12433）五篇从推荐、生物、工业 MoE、蒸馏、理论五个方向互证"共享权重循环加深度"的帕累托优势。
5. **稀疏注意力的加速红利在音视频生成兑现且"加速同时提质"**：StripeAttn（12344，1.767× 且 VBench 总分反升）、F2Edit（13358，24 FPS 流式）、TAPS（13017）共同说明全注意力中存在大量有害注意力。
6. **蒸馏社区转向机制与统计**：11691（错误进口机制+审计）、12553（生存分析加权）、13544（恢复/迁移/遗忘三量）、12969（安全退化）四篇把 OPD 从"好用的配方"变成"可测量、可审计、可加安全算子"的对象。

## 五、本期评分依据摘选

- **PRQ 复现 5 分**：1-bit 前沿需 10B–20B token QAD 蒸馏与分层搜索编码器，中小团队难复现；toy 率失真部分可验（本仓库已验）。
- **TAPS 创新 8 分**：首次把"去噪步轴上的精度调度"形式化为终端误差选址问题，免训练且跨模型迁移；复现 6 分因需 reference 轨迹测量。
- **11997 复现 8 分**：llama.cpp 真实 kernel 对照 + 84 组合矩阵是可直接复用的实验模板。
- **12170 BLADE 复现 6 分**：方法本身单 GPU 可跑（相对 MaskLLM 的 1000+ GPU 小时大幅改善），但 Gumbel-softmax 块级搜索工程细节多。
- **12722 THiS 复现 3 分**：加速器 RTL/硬件平台依赖，纯算法层难以复现端到端数字。
