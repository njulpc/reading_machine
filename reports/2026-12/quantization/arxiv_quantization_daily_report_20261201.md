# arXiv 模型压缩论文日报 —— 2026-12-01

> **运行信息**：运行日 R = 2026-12-02（Asia/Shanghai）；检索窗口为 R-3 / R-2 / R-1，即 **2026-11-29、2026-11-30、2026-12-01** 三个完整自然日（本地时区 00:00–23:59）；日报主日期 = R-1 = 2026-12-01。分支：`feature/arxiv-daily-2026-12-02`。

## 0. 结论速览

- **窗口语义相关论文总数：47**（逐日 15 / 24 / 8）
- **历史重复：0**；**本次新增：47**（去重后全部为本分支新分析）
- 分类统计：quantization **10**、pruning **8**、knowledge_distillation **11**、other **18**
- 10 篇 quantization 论文均已做 Qwen3-0.6B 目标的真实代码复现（synthetic 全部本机通过；qwen 模式因托管 Python 无 torch 被阻塞，如实记录）

## 1. 检索覆盖审计（未使用 arXiv 官方 API）

数据源为 arXiv 官方 HTML 页面：cs.LG / cs.CL / cs.CV / cs.AI / cs.AR 五个分类的 `/list/<cat>/new` 与 `/list/<cat>/recent`（replacement 排除；new 与 cross 均覆盖）。检索日期窗口内的每条记录均打开 `/abs/<id>` 详情页，以 **Submission history 中 v1 真实提交时间**归日，公告日期未用作归属依据。

| 分类 | /new 显示总数（new/cross/replacement） | /recent 窗口目标组覆盖 |
| --- | --- | --- |
| cs.LG | 860（282/273/305） | Tue 555、Mon 394 完整（recent 总 1884） |
| cs.CL | 344（142/78/124） | Tue 220、Mon 188 完整（recent 总 854） |
| cs.CV | 778（493/83/202） | Tue 576/576、Mon 410/410 完整（页面 show=2000 截断，窗口外分组为 first-N） |
| cs.AI | 872（208/392/272） | Tue 600/600、Mon 410/410 完整（页面 show=2000 截断，同上） |
| cs.AR | 49（30/8/11） | Tue 38、Mon 20 完整（recent 总 123） |

- **阳性对照**：recent 页面中窗口外相邻日期分组（Thu 2026-11-26、Wed 2026-11-27、Tue 2026-11-24）均可见，确认日期分组机制正常工作。
- **详情页核验**：2549 个唯一记录全部成功抓取 `/abs` 页（失败 0）；窗口内本地 v1 计数：2026-11-29 = 322、2026-11-30 = 598、2026-12-01 = 134（合计 1054）。
- **语义判定**：对 1054 条窗口记录逐条读标题+摘要，关键词仅用于排序与复核；宽关键词候选 612 条，经语义人工复核确认 47 篇属于模型压缩。
- **公告批次边界（如实说明）**：运行时（2026-12-02 00:43 CST）arXiv `/new` 页面仍为 “Tuesday, 1 December 2026” 公告批次。2026-12-01 本地日末尾提交、尚未进入当前公告批次的 v1 无法从机制上保证已覆盖；这部分将由后续运行的三天窗口自动回查。

## 2. 历史去重审计

- 远端日更分支数：**57**（全部 `origin/feature/arxiv-daily-*`，遍历无失败）
- 历史已分析论文（存在真实 `tech_analysis.md` 的规范化 ID）：**639**
- metadata 交叉核验：metadata ID 共 642，其中仅 metadata 无正文 3 条（按规则不计为已完成）
- 窗口内跨日期/跨分类/跨关键词重复：**0**；与历史 639 集合重复：**0**（`excluded_duplicate_ids=[]`）
- 最终新增：**47**，与历史已分析集合交集为空

## 3. 论文总表（47 篇，四维评分 1–10）

评分维度：精度效果 / 压缩倍率 / 创新性 / 可复现性。评分依据见第 4 节评分标准，表中“一句话结论”即各论文评分的核心依据摘要。

| 提交日期 | arXiv ID | 分类 | 标题 | 精度 | 压缩 | 创新 | 复现 | 一句话结论 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-29 | [2611.38968](https://arxiv.org/abs/2611.38968) | quantization | Joint KV-Cache and Recurrent-State Quantization in Hybrid Linear-Attention LLMs | 8 | 8 | 8 | 6 | 首次把同一内存预算显式分配到 KV cache 和 recurrent state，证明二者误差弱耦合，并给出误差反馈下的低比特配置。 |
| 2026-11-29 | [2611.39003](https://arxiv.org/abs/2611.39003) | quantization | PTQ-NAS-Bench: A Multi-Scheme Post-Training Quantization Benchmark for Hardware-Efficient Architecture and Scheme Co-Search | 8 | 7 | 7 | 9 | PTQ-NAS-Bench 为 15,625 个 NAS-Bench-201 架构提供多精度真实量化准确率，并用 PTQ-CoNAQ 给出 BitOps 约束下的参考搜索管线。 |
| 2026-11-29 | [2611.39032](https://arxiv.org/abs/2611.39032) | quantization | Reducing Memory Traffic in FP4 LLM Training | 7 | 9 | 8 | 5 | 把梯度量化下沉到生产者 kernel 并让 FP32 累加常驻寄存器，消除 NVFP4 训练中非必要的全局显存边界。 |
| 2026-11-29 | [2611.39103](https://arxiv.org/abs/2611.39103) | quantization | ReCoNav: On-Demand Compensation for Quantized Vision-and-Language Navigation | 8 | 6 | 8 | 6 | ReCoNav 只在动作不确定时启用低秩补偿，以少量重算恢复量化 VLN 的闭环导航成功率。 |
| 2026-11-29 | [2611.39144](https://arxiv.org/abs/2611.39144) | quantization | ZenMargin: Margin-Refined Two-Limb FP4 Attention for Long-Context Language Models | 9 | 8 | 9 | 5 | ZenMargin 用因果中心化、Hadamard 平滑与主次两个 4-bit limb 保留检索 margin，在无需 FP16 备份的情况下加速长上下文 attention。 |
| 2026-11-29 | [2611.39190](https://arxiv.org/abs/2611.39190) | quantization | CMPQ: Compensatory Quantization via Input-Aware Hessian Damping | 8 | 7 | 8 | 7 | CMPQ 用量化链中已污染的输入信息重塑 GPTQ 曲率，把补偿预算重新投向干净输入子空间并阻断误差传播。 |
| 2026-11-29 | [2611.39201](https://arxiv.org/abs/2611.39201) | quantization | NestMSQ: Nested Multi-State Quantization for Fast and Accurate LLM Prefill and Decoding | 8 | 8 | 8 | 7 | NestMSQ 把 4-bit 速度模式嵌入 INT8 权重中，同一 checkpoint 支持 W4A4、W8A8、W4A16、W8A16 四种 prefill/decode 模式。 |
| 2026-11-29 | [2611.39210](https://arxiv.org/abs/2611.39210) | pruning | CORA: Geometry- and Question-Aware Token Pruning for Multi-View 3D Reasoning in VLMs | 8 | 7 | 7 | 6 | CORA 在 vision encoder、LM 前和 LM 后层三处协同压缩，用场景复用换取低预算下的 3D 证据保留。 |
| 2026-11-29 | [2611.39215](https://arxiv.org/abs/2611.39215) | pruning | ActPrune: Action-Sensitive Pruning of Gaussian World Models for Robotic Manipulation | 7 | 7 | 8 | 6 | ActPrune 根据动作对 Gaussian 位置和运动系数的 Jacobian 敏感性排序，而非按渲染质量排序。 |
| 2026-11-29 | [2611.39240](https://arxiv.org/abs/2611.39240) | pruning | Dynamic Hybrid Sparse Pruning via Fine-grained Sensitivity Allocation for Large Language Models | 8 | 7 | 8 | 7 | SGHS 把全局稀疏目标重新分配到矩阵和子块，用异构 N:M 模式在相同压缩率下保护敏感区域。 |
| 2026-11-29 | [2611.39489](https://arxiv.org/abs/2611.39489) | knowledge_distillation | Offline Cross-Tokenizer Distillation on a UTF-8 Byte Clock at Zero Teacher VRAM | 8 | 8 | 9 | 7 | 在 UTF-8 byte clock 上用 INT4 PCA 压缩的教师隐状态进行离线蒸馏，显著降低小 GPT-2 的 perplexity。 |
| 2026-11-29 | [2611.39519](https://arxiv.org/abs/2611.39519) | other | Omni-modal Compression can be Surprisingly Simple | 8 | 7 | 7 | 8 | SOC 证明均匀时间预算、内在 attention saliency 与中层 question-aware 细化即可超过复杂手工压缩。 |
| 2026-11-29 | [2611.39690](https://arxiv.org/abs/2611.39690) | knowledge_distillation | Boosting Knowledge Diversity, Accuracy, and Stability via Tri-Enhanced Distillation for Domain Continual Medical Image Segmentation | 8 | 5 | 7 | 6 | 用随机知识增强、自适应知识迁移和全局不确定融合，分别修复蒸馏、迁移和融合阶段的遗忘问题。 |
| 2026-11-29 | [2611.39694](https://arxiv.org/abs/2611.39694) | other | Breaking the KV Cache Bottleneck in Looped Transformers with Shared Token Latents | 8 | 8 | 8 | 6 | TALA 把每个 token 的初始表示作为跨层/跨 recursion 共享 base，再补 compact stage latent，显著降低 looped Transformer 的 KV 存储。 |
| 2026-11-29 | [2611.39696](https://arxiv.org/abs/2611.39696) | quantization | DIAPASON: Quantization-Aware Self-Distillation for Classification and Dense Prediction on the GAP9 Microcontroller | 8 | 8 | 8 | 7 | DIAPASON 从全精度 teacher 向量化 student 蒸馏输出、像素、亲和力和场景信息，实现全整数低比特边缘部署。 |
| 2026-11-30 | [2611.39838](https://arxiv.org/abs/2611.39838) | knowledge_distillation | Rethinking On-Policy Distillation in Diffusion Models: Phenomenology and Insights | 8 | 7 | 8 | 7 | 系统分析 on-policy distillation 的迁移选择性，并用前缀编辑 rollout 与初始化参考外推减少 44.5% 主动训练时间。 |
| 2026-11-30 | [2611.39843](https://arxiv.org/abs/2611.39843) | knowledge_distillation | Fork Preference Distillation | 8 | 5 | 8 | 7 | FPD 在 teacher 与 foil policy 首选 token 分叉处加入软标签 Bradley-Terry loss，解决 OPD 对罕见优选 token 缺少替代反馈的问题。 |
| 2026-11-30 | [2611.39925](https://arxiv.org/abs/2611.39925) | other | RAVEL-KV: Request-Level Analysis of Violation Events in KV-Cache Compression | 7 | 7 | 9 | 6 | RAVEL-KV 把压缩从平均分数问题重构为 request-level risk 问题，并展示轻量预测器与 oracle 的巨大自适应空间。 |
| 2026-11-30 | [2611.39940](https://arxiv.org/abs/2611.39940) | knowledge_distillation | TSD: Few-Step Video Diffusion with Temporal Subspace Distillation | 8 | 6 | 8 | 6 | TSD 把 video latent 分解为时间均值与零均值偏差，分别监督持久视觉内容和动态变化，防止少步学生运动塌缩。 |
| 2026-11-30 | [2611.40111](https://arxiv.org/abs/2611.40111) | other | Where You Backpropagate Matters: Token Hypothesis for Memory-Efficient Fine-Tuning | 7 | 8 | 8 | 7 | 只对少量 token position 反向传播，在 full forward 下显著降低 fine-tuning 的 activation memory。 |
| 2026-11-30 | [2611.40234](https://arxiv.org/abs/2611.40234) | other | MEROS: The More a ViT Sees, the Less Precise It Needs to Attend | 8 | 7 | 8 | 7 | MEROS 对局部 attention tile 精确计算、对 diffuse far field 做输入无关分层采样，以无训练方式替代全局 attention。 |
| 2026-11-30 | [2611.40264](https://arxiv.org/abs/2611.40264) | other | PrefixChain: Compact Prefix Caching for Hybrid LLMs | 8 | 8 | 8 | 5 | PrefixChain 用 anchor I-state 与低秩 residual P-state 的闭环链压缩 recurrent state checkpoint，并和 KV cache 协同逐出。 |
| 2026-11-30 | [2611.40337](https://arxiv.org/abs/2611.40337) | knowledge_distillation | Mining the Shadows: Distilling Dark Ranking Knowledge for OOD Detection | 8 | 5 | 8 | 7 | 把 ranking-based OOD detector 形式化为一种 KD，用 PL-KD 保持暗排名知识并提升 in-distribution 准确率。 |
| 2026-11-30 | [2611.40371](https://arxiv.org/abs/2611.40371) | knowledge_distillation | VideoTED: Tree-Guided Evidence Distillation for Open-Vocabulary Action Recognition | 8 | 5 | 8 | 6 | VideoTED 用 ActionTree-97k 的层级支持关系调节 token-level credit，并加入参考轨迹学习以改善未见动作识别。 |
| 2026-11-30 | [2611.40453](https://arxiv.org/abs/2611.40453) | pruning | PruneCheck: Closed-Loop Selection for Safe Pruning of Vision-Language-Action Policies | 8 | 6 | 8 | 6 | PruneCheck 用预注册 paired ablation 在相同初始状态下选择保留组件，避免离线 importance score 选到闭环不可用的连接。 |
| 2026-11-30 | [2611.40469](https://arxiv.org/abs/2611.40469) | other | KVSeal: Serving Long-Context LLMs with Losslessly Compressed KV Caches | 9 | 8 | 8 | 6 | KVSeal 利用 BF16 KV exponent 的强集中性设计分页无损编码，让压缩页成为 resident KV cache 的默认形态。 |
| 2026-11-30 | [2611.40486](https://arxiv.org/abs/2611.40486) | other | A Shared Future-Attention Direction in Key Space for KV Cache Eviction | 8 | 8 | 8 | 7 | FAS-KV 将 cumulative future attention 近似为 key space 中的一条共享线性方向，实现低开销 token 逐出。 |
| 2026-11-30 | [2611.40586](https://arxiv.org/abs/2611.40586) | quantization | SelfQuant: How Language Models Quantize Themselves Under a Fixed Memory Budget | 8 | 8 | 9 | 7 | SelfQuant 让 frozen BF16 模型自己评估权重并编写混合精度配置，在不超过 4-bit 权重预算的情况下超过 GPTQ、AWQ-lite 和 RTN。 |
| 2026-11-30 | [2611.40616](https://arxiv.org/abs/2611.40616) | knowledge_distillation | Future-distilled Spectral Enhancement for Long-term Time Series Forecasting | 8 | 5 | 8 | 6 | FSE 在训练时用 ground-truth future spectrum 作为 privileged teacher，推理时移除教师并让学生引导轻量频谱校正。 |
| 2026-11-30 | [2611.40787](https://arxiv.org/abs/2611.40787) | other | MOSAIC-VLA: Merged Visual Tokens Need Their Weight Back | 8 | 6 | 8 | 6 | MOSAIC-VLA 识别合并 token 造成的 readout dilution，并用 log member count bias 与自适应空间划分恢复闭环控制成功率。 |
| 2026-11-30 | [2611.40797](https://arxiv.org/abs/2611.40797) | pruning | Exceeding Structural Pruning for Diffusion Transformers without Training | 8 | 8 | 8 | 7 | XSP 用低秩 AdaLN、动态规划确定 FFN 架构和局部最小二乘恢复，在 50% 剪枝下无需梯度恢复训练。 |
| 2026-11-30 | [2611.40827](https://arxiv.org/abs/2611.40827) | quantization | KLI-Quant: Task-Sensitive W4A4 Quantization for Diffusion Models via Decoupled Activation and Weight Error Control | 8 | 9 | 8 | 7 | KLI-Quant 将校准目标按下游敏感度加权，并把低秩 bypass 与残差权重的误差目标解耦。 |
| 2026-11-30 | [2611.40952](https://arxiv.org/abs/2611.40952) | knowledge_distillation | Progress-Aware On-Policy Distillation for Multimodal Agents | 8 | 5 | 8 | 6 | Δ-OPD 根据 answer readiness 的变化选择 reverse KL 或 forward KL，抑制低进度 continuation。 |
| 2026-11-30 | [2611.40960](https://arxiv.org/abs/2611.40960) | other | LACE: LLM-Anchored Compact Experts for Irregular Time-Series Forecasting | 7 | 9 | 9 | 7 | LACE 用 frozen LLM 在离线编译阶段生成低秩坐标，得到仅 1,992–6,867 个可训练参数的不规则时间序列预测器。 |
| 2026-11-30 | [2611.40982](https://arxiv.org/abs/2611.40982) | pruning | Noise as Pruning: Quadratic-Form Minimization for Neural Networks on Noisy Hardware | 8 | 6 | 9 | 7 | NaP 把 noisy hardware 的噪声参数当作被剪枝权重，用 PMQ 的伪逆加零空间解恢复性能。 |
| 2026-11-30 | [2611.41038](https://arxiv.org/abs/2611.41038) | pruning | Calibrate to the Clock, Not to FLOPs: Token Reduction Schedules for Vision Transformers | 8 | 7 | 7 | 8 | CalToR 按目标 GPU、batch size 和吞吐约束选择 token operator、位置和数量，避免 FLOPs 降低但墙钟不降。 |
| 2026-11-30 | [2611.41374](https://arxiv.org/abs/2611.41374) | other | Beyond Pairwise Similarity: Efficient Token Compression via Spatiotemporal Basis Construction in Video Large Language Models | 8 | 8 | 8 | 6 | MTRC 用可重建性而非 pairwise similarity 判断冗余，构造 compact spatiotemporal basis 表示视频信息。 |
| 2026-11-30 | [2611.41395](https://arxiv.org/abs/2611.41395) | other | HeadMem: Turning an LLM's Retrieval Heads into a Compact Memory for Later Question | 8 | 9 | 9 | 6 | HeadMem 只保存模型检索 head 的压缩 key，以 290× 低于 KV cache 的内存支持后续问题重读。 |
| 2026-11-30 | [2611.41446](https://arxiv.org/abs/2611.41446) | other | ReSQue: Representative Surrogate Query for Streaming Video KV Cache Compression | 8 | 8 | 8 | 6 | ReSQue 学习一组可复用 query 来近似未来问题的 oracle attention，从而在问题未知时保留高价值 key。 |
| 2026-12-01 | [2611.41489](https://arxiv.org/abs/2611.41489) | other | DINO-WAM: What Matters for Compact World-Action Learning in Visual Feature Space | 8 | 7 | 8 | 6 | DINO-WAM 以 0.4B 参数、无 embodied pretraining，在视觉特征空间联合学习动作和未来特征，达到高 LIBERO 成功率。 |
| 2026-12-01 | [2611.41533](https://arxiv.org/abs/2611.41533) | knowledge_distillation | OOD Generalization using Confidence Aware Multi-Teacher Knowledge Distillation | 8 | 6 | 7 | 7 | 用分别偏向 texture、shape 等视觉线索的多个教师训练 compact student，使其在 cue-conflict 与分布偏移下更均衡。 |
| 2026-12-01 | [2611.41600](https://arxiv.org/abs/2611.41600) | knowledge_distillation | FlowStride: Few-Step Flow Matching Policies for Distilling Multi-Gait Humanoid Locomotion | 8 | 7 | 8 | 6 | FlowStride 用确定性 ODE 的少量 Euler steps 把快慢两种专家 gait 蒸到一个条件策略中，显著减少控制 FLOPs。 |
| 2026-12-01 | [2611.41720](https://arxiv.org/abs/2611.41720) | other | Fast to Start, Slow to Finish: Revisiting Position-Independent Caching for Reasoning Models | 8 | 6 | 8 | 8 | 统一复现八种 PIC 方法后，提出 standalone offset、固定文本编译和 mean-change propagation 三步修复，在 20% recompute 下改善大多数配置。 |
| 2026-12-01 | [2611.41748](https://arxiv.org/abs/2611.41748) | pruning | StairDrop: Hierarchical Token Dropping for Diffusion Transformers | 8 | 7 | 8 | 7 | StairDrop 让 token 参与数沿深度逐级收缩再在输出侧逐级恢复，以一半 SPRINT 训练计算达到同等 FID。 |
| 2026-12-01 | [2611.41777](https://arxiv.org/abs/2611.41777) | other | From Overhead to Memory: Consolidating Visual Evidence into Timestamps for Temporal-Aware Token Compression in Streaming Video LLMs | 8 | 7 | 9 | 6 | CoverFold 保护时间变化并折叠相似证据，TEC 再通过 frozen LLM 的 timestamp attention pathway 将丢弃细节写入 timestamp。 |
| 2026-12-01 | [2611.41819](https://arxiv.org/abs/2611.41819) | other | Prefix-LM: Prefix-Invariant Transformers for Width-Adaptive Progressive Inference | 8 | 7 | 9 | 7 | 用 block-triangular maps 保证小宽度子模型输出是大模型的前缀，实现可复用 KV cache 的宽度渐进推理。 |
| 2026-12-01 | [2611.41874](https://arxiv.org/abs/2611.41874) | other | Millie 2: Streaming a 177-Billion-Parameter Language Model on Phones at Million-Token Context | 8 | 10 | 9 | 4 | Millie 2 通过 expert residency 预测、Residency-Biased Attention 和共享 scale 训练，让 177B、百万上下文模型在 12GB 手机上运行。 |

## 4. 评分标准

- **精度效果**：论文报告的精度/质量保持程度。10 = 无损或反超基线；8–9 = 有明确具体数字的轻微损失；6–7 = 有损失但仍可用；≤5 = 损失明显。
- **压缩倍率**：内存/FLOPs/延迟/参数量收益。10 = 数量级（如 177B→12GB 手机）；8–9 = ≥2× 量级收益；6–7 = 30–50% 量级；5 = 收益有限或非压缩主目标。
- **创新性**：新机制/新理论视角/新问题定义。9 = 视角级创新；8 = 机制级创新；7 = 组合式改进。
- **可复现性**：算法描述清晰度、benchmark/代码可用性、硬件依赖。8–9 = 有 benchmark 或完整可复现管线；7 = 算法清晰无硬件门槛；4–6 = 系统级/专用 kernel 依赖。

## 5. 整体分析

### 5.1 量化（10 篇）

本期量化研究呈现三个集中趋势：

1. **KV cache / state 成为新主战场**：2611.38968（联合 KV/state 预算分配）、2611.39144（two-limb FP4 attention）都以“内存预算分配”而非单张量精度为核心问题；2611.39201（嵌套多精度）则把同一 checkpoint 的 多推理模式作为部署卖点。
2. **GPTQ 系的精细化**：2611.39190（CMPQ 的 divergence 感知 Hessian damping）与 2611.40586（SelfQuant 的模型自我混合精度搜索）都在既有 PTQ 框架内做目标函数/搜索信号的创新，且都报告超过 GPTQ/AWQ-lite 基线。
3. **FP4 进入训练侧**：2611.39032 把 NVFP4 从推理扩展到训练流量优化，与 2611.39144 的推理侧 FP4 形成呼应；2611.39003（PTQ-NAS-Bench）则为量化方案选择提供 15,625 架构级的可复现基准。

### 5.2 剪枝（8 篇）

剪枝方向的明显信号是“按真实闭环/真实延迟评估”：2611.40453（PruneCheck）反对离线 importance 排序，2611.41038（CalToR）反对 FLOPs 代理而直接按墙钟延迟排日程，2611.40982（NaP）把硬件噪声当作被剪枝变量用二次型补偿恢复。2611.40797（XSP）在 50% 剪枝下无需梯度恢复训练，是训练-free 结构剪枝的强结果。

### 5.3 知识蒸馏（11 篇）

蒸馏论文集中于**少步生成**（2611.39838 PrefixOPD、2611.39940 TSD、2611.41600 FlowStride）与**偏好/on-policy 信号**（2611.39843 FPD、2611.40952 Δ-OPD）；2611.39489 的零教师显存跨 tokenizer 离线蒸馏（INT4 PCA 教师隐状态）是部署友好度最高的思路。

### 5.4 其他（18 篇，KV cache/内存/系统压缩）

KV cache 方向细分明显：无损编码（2611.40469 KVSeal）、逐出策略（2611.40486 FAS-KV、2611.41446 ReSQue）、长期记忆（2611.41395 HeadMem，290× 内存节省）、prefix 系统（2611.40264 PrefixChain、2611.41720 PIC 复评、2611.41819 Prefix-LM 宽度渐进）。系统级亮点是 2611.41874（Millie 2，177B 模型在 12GB 手机上运行）。

## 6. Quantization 复现汇总（Qwen3-0.6B 目标）

10 篇量化论文的复现代码位于 `scripts/quantization/<arxiv_id>/`（README.md + demo.py），共享工具为 `scripts/quantization/qwen3_common.py`（group RTN、FP4/NVFP4、Hadamard、SVD、GPTQ-lite、KL 代理、Qwen 加载入口）。测试入口：`scripts/quantization/test_quantization_reproductions.py`。

| arXiv ID | 复现要点 | synthetic 实测结果 |
| --- | --- | --- |
| [2611.38968](https://arxiv.org/abs/2611.38968) | KV/state 联合预算分配 + 误差反馈 | budget=10→KV 4bit+state 6bit；误差反馈 err 0.110 vs 无反馈 1.817 |
| [2611.39003](https://arxiv.org/abs/2611.39003) | PTQ 配置搜索 + BitOps 约束 | 4 层配置 W2/W8/W8/W2，BitOps 预算 629145 内选出 |
| [2611.39032](https://arxiv.org/abs/2611.39032) | producer-local FP4 + FP32 累加 + two-microbatch | grad1 err 0.027、grad2 err 0.074，流量比 0.125 |
| [2611.39103](https://arxiv.org/abs/2611.39103) | W4 主干 + 激活加权低秩补偿 + 熵触发 | w4 err 0.738→补偿 0.686；熵触发率 smooth 1.000/outlier 0.406 |
| [2611.39144](https://arxiv.org/abs/2611.39144) | 因果中心化+Hadamard+two-limb FP4+margin gate | top1 命中 0.719→0.875；residual limb 仅 12.5% 块 |
| [2611.39190](https://arxiv.org/abs/2611.39190) | GPTQ divergence 感知阻尼 | OOD err 标准 0.847→div-damped 0.093 |
| [2611.39201](https://arxiv.org/abs/2611.39201) | INT8 嵌套 INT4 多模式 | W4A4 0.708、W8A8 0.622、W4A16 0.631、W8A16 0.621 |
| [2611.39696](https://arxiv.org/abs/2611.39696) | 自蒸馏 QAT（LSQ 式 scale + STE） | w4 PTQ err 0.104→自蒸馏 0.090，蒸馏损失 0.031→0.023 |
| [2611.40586](https://arxiv.org/abs/2611.40586) | 固定 byte 预算混合精度搜索（KL 代理） | 分配 [8,8,4,4,8,4]，KL 0.982 vs uniform 0.996 |
| [2611.40827](https://arxiv.org/abs/2611.40827) | 敏感度加权 + 低秩 bypass + 两阶段校准 | w4 err 0.620→bypass 0.465→两阶段 0.186 |

**运行方式与阻塞说明（如实记录）**：

- 验证命令：`python scripts/quantization/test_quantization_reproductions.py`（10/10 PASS）。
- synthetic 模式为纯 NumPy 小张量算法验证，本机真实执行并记录输出；未伪造任何结果。
- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError`），无法加载 Qwen/Qwen3-0.6B 权重执行真实前向；`qwen3_common.try_load_qwen` 真实尝试导入并原样打印失败原因。
- 2611.38968 的论文目标为 hybrid linear-attention 模型（含 recurrent state），Qwen3-0.6B 为稠密 full-attention 架构，复现为兼容端口，不声称复现 state 语义。

## 7. 证据与限制

- 47 篇全部有 arXiv `/abs` 摘要页 + Submission history（v1 时间）证据；43 篇有官方 HTML 全文，4 篇（2611.39843、2611.40586、2611.40982、2611.41819）HTML 不可用，已从官方 PDF 提取正文。
- 评分与一句话结论来自对摘要与全文的精读；hardware/kernel 级收益为论文报告值，未在本机复测。
- 公告批次边界见第 1 节；未被当前批次覆盖的 Dec 1 日尾提交将由后续窗口回查。
