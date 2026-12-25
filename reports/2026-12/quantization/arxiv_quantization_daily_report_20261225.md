# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-25
- **运行日（R）**: 2026-12-26（本地时区 Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-23 ~ 2026-12-25（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入，公告日期不作依据）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-26

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 74 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1255 个 |
| 本次三天窗口 v1 候选总数 | 1173 篇（12-23: 602 / 12-24: 489 / 12-25: 82） |
| 窗口内语义相关（关键词预筛+人工复核后） | 271 篇（12-23: 141 / 12-24: 114 / 12-25: 16） |
| 窗口内与历史重复的 ID（已排除） | 30 个（12-23: 27 / 12-24: 3 / 12-25: 0）：2612.37363, 2612.37417, 2612.37426, 2612.37542, 2612.37607, 2612.37709, 2612.37744, 2612.38260, 2612.38347, 2612.38367, 2612.38485, 2612.38488, 2612.38535, 2612.38596, 2612.38637, 2612.38659, 2612.38694, 2612.38695, 2612.38729, 2612.38796, 2612.38845, 2612.38937, 2612.39014, 2612.39026, 2612.39043, 2612.39087, 2612.39343, 2612.39449, 2612.39466, 2612.39602 |
| 排除历史重复后进入语义复核 | 241 篇（12-23: 114 / 12-24: 111 / 12-25: 16）+ 零命中标题广义词扫描 902 篇补录 4 篇 |
| 本次新增分析 | 42 篇（12-23: 2 / 12-24: 36 / 12-25: 4） |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

重复 ID 全部来自昨日分支（feature/arxiv-daily-2026-12-25，窗口 12-22~12-24）已分析集合，与"历史去重只认 tech_analysis.md 真实存在"的规则一致；metadata 中有 ID 而无 tech_analysis.md 的情况不计为已完成。窗口三日公开相关均非零，去重后新增 42 篇。

## 二、逐日分布与分类

- 新增按 v1 提交日：2026-12-23 → 2 篇；2026-12-24 → 36 篇；2026-12-25 → 4 篇
- 按类别：量化（精读+复现）8 篇；剪枝 6 篇；蒸馏 6 篇；其他 22 篇
- 按分析级别：六节精读 8 篇；三节基础分析 34 篇

## 三、论文总表（42 篇新增）

| arXiv ID | 标题 | 类别 | 级别 | v1 日期 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|
| 2612.39875 | Quantized Tensor-Train Compressed Neural Operators for 3D Extended-Magnetohydrodynamics Simulation | 量化 | 精读 | 2026-12-24 | 7 | 10 | 8 | 6 |
| 2612.40254 | Closing the Quantization Gap at Runtime: Online Error Compensation and Dynamic Precision for MoE Speculative Decoding | 量化 | 精读 | 2026-12-24 | 8 | 7 | 9 | 7 |
| 2612.40315 | GLUQuant: Leveraging Expert Activation Geometry for 2-Bit Diffusion MoEs | 量化 | 精读 | 2026-12-24 | 8 | 9 | 8 | 7 |
| 2612.40477 | KVSteer: Configuration-Aware Mixed-Precision KV Cache Allocation for Sparse MoE Models | 量化 | 精读 | 2026-12-24 | 8 | 7 | 8 | 7 |
| 2612.40738 | MacroFit: Hardware-Efficient Macro Scaling for MXFP4 Quantization | 量化 | 精读 | 2026-12-24 | 7 | 6 | 7 | 5 |
| 2612.40897 | How Many Bits Does Intelligence Need? A Three-Term First-Principles Law Connecting Bit-Plane Arithmetic, Fisher Water-Filling, and Decision Flips | 量化 | 精读 | 2026-12-24 | 9 | 7 | 10 | 7 |
| 2612.41241 | DuetQ: Jointly Optimizing Codebooks and Assignments for Low-Bit Post-Training Quantization | 量化 | 精读 | 2026-12-25 | 8 | 7 | 8 | 8 |
| 2612.41358 | Group-Splat: Ray-Consistently Quantized Gaussian Features for 3D Scene Segmentation | 量化 | 精读 | 2026-12-25 | 7 | 7 | 7 | 5 |
| 2612.40296 | MedScissor: Towards General and Efficient Medical Image Understanding with Vision-Language Models | 剪枝 | 基础分析 | 2026-12-24 | 7 | 7 | 6 | 4 |
| 2612.40326 | AnomalyPruning: Crop-Adaptive and Attention-Distilled Token Pruning for Industrial Anomaly Detection with Large Multimodal Models | 剪枝 | 基础分析 | 2026-12-24 | 7 | 7 | 7 | 4 |
| 2612.40345 | Fast Touch Processing via Tactile Token Pruning | 剪枝 | 基础分析 | 2026-12-23 | 6 | 6 | 6 | 4 |
| 2612.40394 | DECANT What You Distill: Trait-Agnostic Removal of Subliminal Traits via Drift-Guided Adapter Pruning | 剪枝 | 基础分析 | 2026-12-24 | 7 | 6 | 8 | 4 |
| 2612.40503 | PlanePruner: Plane-Guided Visual Token Compression for 3D Spatial Reasoning | 剪枝 | 基础分析 | 2026-12-24 | 7 | 7 | 7 | 4 |
| 2612.40712 | Beyond Ranking: How Score Spacing Shapes Visual Token Pruning | 剪枝 | 基础分析 | 2026-12-24 | 7 | 6 | 8 | 5 |
| 2612.40267 | Dormant Traits: Distilled Image Generators Silently Inherit Their Teachers' Hidden Behaviour | 蒸馏 | 基础分析 | 2026-12-24 | 7 | 4 | 9 | 6 |
| 2612.40399 | A Survey on Knowledge Distillation of Vision-Language Models | 蒸馏 | 基础分析 | 2026-12-24 | 6 | 4 | 5 | 3 |
| 2612.40441 | Why Do So Few Tokens Suffice for On-Policy Distillation? A Gradient-Based Analysis | 蒸馏 | 基础分析 | 2026-12-24 | 7 | 4 | 7 | 4 |
| 2612.40580 | Do Soft Prompts Reduce Capability Interference in Multi-Teacher On-Policy Distillation? | 蒸馏 | 基础分析 | 2026-12-24 | 6 | 4 | 7 | 4 |
| 2612.40749 | What Drives On-Policy Self-Distillation? From Privileged Information to Epistemic Contrast | 蒸馏 | 基础分析 | 2026-12-24 | 7 | 4 | 8 | 4 |
| 2612.41022 | Self Decision Distillation: From Token Prediction to Jev-Like Typed Decision Making | 蒸馏 | 基础分析 | 2026-12-24 | 7 | 6 | 7 | 4 |
| 2612.40067 | Keys Before Queries: Predicting Key Importance for Long-Context LLM Inference | 其他 | 基础分析 | 2026-12-24 | 7 | 6 | 7 | 4 |
| 2612.40182 | Godwit: Burning Model Weights for KV Cache During a Single Generation | 其他 | 基础分析 | 2026-12-24 | 7 | 8 | 8 | 4 |
| 2612.40216 | Astra-Attn: Adaptive Sparsity Through Routing and Allocation for Video Diffusion Transformers | 其他 | 基础分析 | 2026-12-24 | 7 | 6 | 7 | 4 |
| 2612.40324 | SIEVE: Estimate-Aware Clustering in the Query-Induced Space for Sparse Attention | 其他 | 基础分析 | 2026-12-24 | 7 | 6 | 7 | 4 |
| 2612.40458 | Rivus: Out of HBM? Serving Infinite Remote CPU KV Cache at Local GPU Speed | 其他 | 基础分析 | 2026-12-24 | 7 | 8 | 7 | 3 |
| 2612.40502 | The 2KB Token: Attending Directly to a Shared Cross-Layer KV Cache | 其他 | 基础分析 | 2026-12-24 | 7 | 9 | 8 | 4 |
| 2612.40521 | PlateauTree: Hardware-Tile-Aligned Draft-Tree Speculative Decoding on Ascend NPUs | 其他 | 基础分析 | 2026-12-24 | 7 | 6 | 6 | 3 |
| 2612.40534 | TokenBox: Reusing Vision Tokens for Fast and Efficient VLM Serving | 其他 | 基础分析 | 2026-12-24 | 7 | 7 | 6 | 4 |
| 2612.40677 | TorchSpec: A Framework for Disaggregated Speculative Decode Training | 其他 | 基础分析 | 2026-12-24 | 6 | 5 | 6 | 3 |
| 2612.40731 | Does Sparse Attention Fail the Heads That Copy? | 其他 | 基础分析 | 2026-12-24 | 6 | 5 | 7 | 5 |
| 2612.40980 | SURCO: Survivor Compensation for Recurrent State Pruning of State Space Models | 其他 | 基础分析 | 2026-12-24 | 7 | 6 | 7 | 4 |
| 2612.40988 | REFORGE: \underline{Re}thinking KV Management \underline{for} Efficient \underline{Ge}nerative Recommendation Serving | 其他 | 基础分析 | 2026-12-24 | 7 | 7 | 6 | 3 |
| 2612.41054 | DualGate: Early Stopping for Reasoning Language Models via Selective KV Cache Probing | 其他 | 基础分析 | 2026-12-24 | 7 | 7 | 7 | 4 |
| 2612.41143 | Good Readers Can Be Poor Writers: KV Cache Reuse in Looped Language Models | 其他 | 基础分析 | 2026-12-24 | 6 | 5 | 7 | 5 |
| 2612.41318 | A Progressively Compensated Linear Indexer for Sparse Attention | 其他 | 基础分析 | 2026-12-25 | 7 | 6 | 7 | 4 |
| 2612.41170 | Expanders meet expressivity -- universal approximation and depth separation in sparse ReLU networks | 其他 | 基础分析 | 2026-12-24 | 7 | 5 | 8 | 3 |
| 2612.39947 | Domain Robust, Fast, And Compact Neural Language Models | 其他 | 基础分析 | 2026-12-24 | 6 | 7 | 6 | 3 |
| 2612.41137 | Shared Sparse Semantic IDs for Autoregressive and Parallel Generative Recommendation | 其他 | 基础分析 | 2026-12-24 | 6 | 6 | 7 | 3 |
| 2612.39962 | Look It Up: A Static Token Table Carries Most of a Routed FFN's Gain | 其他 | 基础分析 | 2026-12-24 | 7 | 8 | 8 | 6 |
| 2612.39900 | SpecGS: Frequency-Spatial Support Coupled Gaussian Splatting for Memory-Efficient Large-Scale Scene Reconstruction | 其他 | 基础分析 | 2026-12-24 | 7 | 8 | 7 | 4 |
| 2612.41245 | Reversing the Matthew Split in KV Retention | 其他 | 基础分析 | 2026-12-25 | 7 | 7 | 8 | 5 |
| 2612.38927 | Understanding and Preventing KV Capacity Driven Metastability in Agentic LLM Serving | 其他 | 基础分析 | 2026-12-23 | 7 | 6 | 7 | 4 |

评分（1-10）依据见第五节；分析全文见 papers/2026-12/<类别>/<arxiv_id>/tech_analysis.md。

## 四、量化论文一句话结论（8 篇精读）

- **2612.39875** Quantized Tensor-Train Compressed Neural Operators for 3D Extended-Magnetohydrodynamics Simulation：QTT 神经算子：谱权重索引二进制展开后 TT 分解，STFNO-QTT 85×、ST-NO-QTT ~400× 压缩仍优于平凡预报，STFNO-TT 41× 且测试误差反降 35%
- **2612.40254** Closing the Quantization Gap at Runtime: Online Error Compensation and Dynamic Precision for MoE Speculative Decoding：VECD-MoE：诊断出 MoE 自投机解码 90% 剩余接受差距来自专家数值误差而非路由，用验证阶段目标观测在路由锥内维护瞬态低秩补偿器（零永久比特），KL −48-50%、4-bit 超均匀 5-bit
- **2612.40315** GLUQuant: Leveraging Expert Activation Geometry for 2-Bit Diffusion MoEs：GLUQuant：发现 GLU 专家 gate_up 读层内共享子空间、down_proj 读每专家私有子空间，按几何记账配共享/私有基 + E8 嵌套格码，2.02 bit 压缩 7.91×、8 任务全胜 2-bit GPTQ
- **2612.40477** KVSteer: Configuration-Aware Mixed-Precision KV Cache Allocation for Sparse MoE Models：KVSteer：稀疏 MoE 上局部 KV 误差排名与端到端功能收益排名系统性不一致，放弃代理指标改在完整配置上按自然执行功能反馈搜索混合精度分配，5-bit KL −7.2%、3.31× 前向加速
- **2612.40738** MacroFit: Hardware-Efficient Macro Scaling for MXFP4 Quantization：MacroFit：MXFP4 行共享宏观因子用稠密 Hessian 按点积输出误差打分（16 候选与行宽无关），替代 MBS 的权重重建准则，Qwen3-8B PPL 13.82→13.31、吞吐仅损 0.44%
- **2612.40897** How Many Bits Does Intelligence Need? A Three-Term First-Principles Law Connecting Bit-Plane Arithmetic, Fisher Water-Filling, and Decision Flips：比特数三项第一性原理定律：Q32 定点累加消除计算漂移后，闭式 b*(M,ε) 统一编码效率/Fisher 注水/决策翻转，预注册盲测命中 0.486% 翻转、6/6 LLM 服从 KL^{1/2} 律、Fisher 注水低比特 KL 降 4.7-22×
- **2612.41241** DuetQ: Jointly Optimizing Codebooks and Assignments for Low-Bit Post-Training Quantization：DuetQ：码本-分配联合 PTQ 的等价重构使两个子问题都有闭式精确解（Hessian 加权质心+最近邻分配），证明收敛与渐近 R-线性率，1-14B 三 LLM 2/3-bit PPL 一致最优
- **2612.41358** Group-Splat: Ray-Consistently Quantized Gaussian Features for 3D Scene Segmentation：Group-Splat：把 SAM 蒸馏到 3D 高斯的软特征量化+正交化为离散组标签，射线一致性使同类高斯聚合，开放词汇与类别无关 3D 分割双提升

## 五、评分依据

- **2612.39875**（极限压缩后仍优于平凡预报（精度7）；QTT 85×/ST-NO-QTT ~400×（压缩10）；索引二进制展开+TT 的算子级压缩（创新8）；合成张量机制复现 45.5×/NMSE 0.647，量级差异如实记录（复现6））
- **2612.40254**（KL −48-50%、4-bit 超均匀 5-bit、盲评 13/16 胜（精度8）；零永久比特运行时补偿（压缩7）；验证阶段免费观测做路由锥内在线补偿的新范式（创新9）；dense 模拟层=专家，KL 降幅复现 31-54%（复现7））
- **2612.40315**（2.02 bit 8 任务全胜 2-bit GPTQ、GSM8K 差 ≤0.9%（精度8）；专家 7.91×、模型 10.6 GB（压缩9）；按存储位置记账的比特分配+GLU 几何诊断（创新8）；跨层重叠 0.707 vs 0.395 方向复现（复现7））
- **2612.40477**（三预算平均任务分最高、5-bit KL −7.2%（精度8）；跨层混合精度预算重分配（压缩7）；完整配置级功能搜索+认证消除（创新8）；局部/功能排名完全不一致强复现（复现7））
- **2612.40738**（8B/12B PPL 下降、0.44% 吞吐代价（精度7）；每行一个因子近免费（压缩6）；点积级误差抵消/加强建模+16 候选常数搜索（创新7）；层级别排序复现但 0.6B 端到端 ppl 负面，如实降分（复现5））
- **2612.40897**（预注册盲测命中 0.486% 翻转、注水 R² 0.986-0.9975（精度9）；省 1.193 bit/参数（压缩7）；Q32 解耦+闭式三项定律+KL^{1/2} 标度律（创新10）；A/B/D 实验复现成功、注水简化版诚实负面（复现7））
- **2612.41241**（三 LLM 2/3-bit PPL 一致最优（精度8）；2-4 bit 码本（压缩7）；子问题精确解+收敛与 R-线性率理论（创新8）；交替优化单调收敛、2-bit 加权损失 −75.4% vs RTN 强复现（复现8））
- **2612.41358**（开放词汇/类别无关分割双提升（精度7）；高斯特征量化（压缩7）；量化+正交化 commit-to-group 的 3D 表示（创新7）；类内散布 8× 收紧机制复现、端到端未复现（复现5））
- **2612.40296**（控精度损失的医学 VLM token 剪枝（精度7）；高分辨率多图 token 削减（压缩7）；通用剪枝策略（创新6）；标准管线（复现4））
- **2612.40326**（裁剪自适应+注意力蒸馏（精度7）；多裁剪高分辨率输入压缩（压缩7）；裁剪感知剪枝（创新7）；专用检测管线（复现4））
- **2612.40345**（剪掉无信息 patch 加速触觉 ViT（精度6）；patch 级剪枝（压缩6）；触觉专用加速问题（创新6）；轻量方法（复现4））
- **2612.40394**（抑制输出并删除学习痕迹（精度7）；adapter 剪枝（压缩6）；与特质无关的潜意识移除（创新8）；分析+剪枝管线（复现4））
- **2612.40503**（几何平面先验保住空间推理（精度7）；多视角长序列压缩（压缩7）；3D 先验引导（创新7）；专用管线（复现4））
- **2612.40712**（分数间距改变保留集与规则优劣（精度7）；视觉 token 剪枝（压缩6）；"间距非排名"的剪枝自由度发现（创新8）；机制简单可验（复现5））
- **2612.40267**（隐藏行为继承的系统性证明（精度7）；蒸馏非压缩（压缩4）；dormant traits 发现（创新9）；玩具实验可复现（复现6））
- **2612.40399**（VLM 蒸馏谱系梳理（精度6）；综述非方法（压缩4）；谱系分类学（创新5）；综述（复现3））
- **2612.40441**（梯度分析解释稀疏监督有效（精度7）；蒸馏非压缩（压缩4）；token 价值的形式化（创新7）；分析类（复现4））
- **2612.40580**（soft prompt 保护既有技能（精度6）；蒸馏非压缩（压缩4）；能力干扰的机制研究（创新7）；分析类（复现4））
- **2612.40749**（特权信息到认知对比的刻画（精度7）；蒸馏非压缩（压缩4）；OPSD 成分分解（创新8）；分析类（复现4））
- **2612.41022**（LLM 适配为类型化决策模型（精度7）；单次前向压缩延迟（压缩6）；Jev-like 决策蒸馏（创新7）；工程框架（复现4））
- **2612.40067**（key 重要性预测移出关键路径（精度7）；选择开销压缩（压缩6）；keys-before-queries 预测（创新7）；推理框架（复现4））
- **2612.40182**（耐力度量推理延长生成长度（精度7）；权重烧给 KV 换长度（压缩8）；GEI 逐步丢弃机制（创新8）；机制新颖（复现4））
- **2612.40216**（误差跨头跨请求的自适应路由（精度7）；视频 DiT 稀疏预算（压缩6）；头×请求二维自适应（创新7）；专用管线（复现4））
- **2612.40324**（质心估计贴合注意力分布（精度7）；query 诱导空间聚类（压缩6）；估计感知聚类（创新7）；方法中等复杂（复现4））
- **2612.40458**（远端 CPU KV 近本地 GPU 速度（精度7）；KV 容量扩展（压缩8）；RDMA 碎片消除数据面（创新7）；系统复杂（复现3））
- **2612.40502**（每 token 147 KB→2 KB 量级（精度7）；跨层共享 KV 缓存（压缩9）；注意力直接作用压缩缓存（创新8）；方法清晰（复现4））
- **2612.40521**（tile 对齐草稿树贴合 NPU（精度7）；投机解码加速（压缩6）；硬件执行特性对齐（创新6）；平台专用（复现3））
- **2612.40534**（免重复视觉编码加速视频服务（精度7）；视觉 token 复用（压缩7）；请求级 token 缓存（创新6）；系统集成（复现4））
- **2612.40677**（解耦训练框架降草稿成本（精度6）；训练成本压缩（压缩5）；disaggregated 训练（创新6）；工程框架（复现3））
- **2612.40731**（复制头被稀疏化破坏的警示（精度6）；稀疏注意力代价（压缩5）；索引器训练目标警告（创新7）；分析类可局部验（复现5））
- **2612.40980**（幸存者补偿处理剪枝损失（精度7）；循环状态剪枝（压缩6）；幸存者补偿机制（创新7）；专用管线（复现4））
- **2612.40988**（生成式推荐 KV 管理重设计（精度7）；长历史 KV 复用（压缩7）；服务侧管理重构（创新6）；系统链路（复现3））
- **2612.41054**（选择性 KV 探测提前停止（精度7）；省无效解码（压缩7）；探测门控早停（创新7）；轻量方法（复现4））
- **2612.41143**（读者-写者能力错配分析（精度6）；循环 LM KV 复用（压缩5）；loop 结构 KV 分析（创新7）；分析类（复现5））
- **2612.41318**（逐步逼近全注意力质量（精度7）；索引头选择修正（压缩6）；补偿信号逐轮修正（创新7）；专用管线（复现4））
- **2612.41170**（万能逼近与深度分离理论（精度7）；结构化稀疏网络（压缩5）；扩展图稀疏 ReLU 表达理论（创新8）；理论论文（复现3））
- **2612.39947**（领域鲁棒紧凑语言模型（精度6）；模型紧凑化（压缩7）；多领域训练方法（创新6）；细节需查全文（复现3））
- **2612.41137**（共享稀疏语义 ID 统一两范式（精度6）；语义 ID 压缩（压缩6）；互补信息 token 设计（创新7）；推荐系统专用（复现3））
- **2612.39962**（静态表恢复 router 降幅 85%（精度7）；丢 FFN 权重重训（压缩8）；router 即参数共享模式的发现（创新8）；GPT-2 实验可复现（复现6））
- **2612.39900**（更少基元+更低显存的城市级 3DGS（精度7）；显存与基元双压缩（压缩8）；频响耦合空间支撑（创新7）；三阶段优化管线（复现4））
- **2612.41245**（受损 prompt 大幅拉起（精度7）；KV 保留重排序（压缩7）；Matthew split 修正（创新8）；免训练后处理（复现5））
- **2612.38927**（生产 trace 恢复近 90% SLO（精度7）；会话级 KV 准入（压缩6）；亚稳态塌陷的诊断与治理（创新7）；系统评估（复现4））

## 六、量化复现（Qwen3-0.6B，CPU 假量化）

| arXiv ID | 复现内容 | 状态 | 关键结果 |
|---|---|---|---|
| 2612.39875 | QTT 压缩管线（索引二进制展开 + TT 分解，合成 16×16×64 谱权重） | 已完成（部分：机制与模式复现） | TT rank8：9.8×/NMSE 3e-5；QTT rank4：45.5×/NMSE 0.647——极限压缩后仍优于平凡预报（1.0），与论文模式一致；量级差异（45.5× vs 85×）归因合成设定，如实声明 |
| 2612.40254 | VECD 低秩在线补偿降低量化草稿-目标 KL（dense 模型层=专家模拟） | 已完成（部分：核心机制复现） | Qwen3-0.6B 取 3 层 gate_proj：W4 RTN 后 rank-16 岭回归+SVD 补偿，KL 降 31.0%/54.3%/43.3%（论文 48-50%，两层在区间内）；dense 非 MoE、合成输入已声明 |
| 2612.40315 | GLU 激活子空间几何诊断（gate_up 共享 vs down_proj 私有）+2-bit 码本 | 已完成（部分：发现方向复现） | 多层 gate_up 输入 top-8 子空间跨层重叠 0.707 vs down_proj 0.395（随机对照 0.031）——共享/私有几何方向成立；dense 验证跨层而非层内跨专家，如实声明；2-bit k-means NMSE ~0.13 |
| 2612.40477 | 局部误差排名 vs 功能排名一致性 + 预算分配搜索（局部贪心 vs 功能搜索） | 已完成（动机与核心论点强复现） | 局部误差排名 [1,3,0,2] vs 功能伤害排名 [3,2,0,1] 完全不一致；12-bit 预算局部贪心 ppl=25459 vs 功能搜索 68.65（参考 ppl 34.49）——局部代理灾难性失败；dense 替代稀疏 MoE 已声明 |
| 2612.40738 | MXFP4 宏观因子选择（MBS 权重准则 vs MacroFit diag/Block-128 Hessian 准则） | 已完成（部分：层级别复现+端到端诚实负面） | 采样层 NMSE：Block-128 0.008041 < diag 0.008152 < RTN 0.008218 ≈ MBS——层级别排序复现；但全模型 ppl 46.81 vs RTN 44.08（fp32 33.82），0.6B 上偏离因子泛化失败，如实记录 |
| 2612.40897 | 三项定律四个实验：Q32 累加漂移 / 切片数 / Fisher 注水 / 翻转标度律 | 已完成（A/B/D 复现成功，C 诚实负面） | A：INT16 网格点积浮点 split 漂移 6.05e4、Q32=0；B：2-slice NMSE 0.562 优于 1-slice 0.982；C：简化 per-column 注水 0.293 输给 RTN 0.149（论文 4.7-22× 增益未复现，归因粒度差异）；D：flips-KL log-log 斜率 0.43（预测 0.5） |
| 2612.41241 | DuetQ 码本-分配交替优化（精确分配 + Hessian 加权质心码本，2-bit） | 已完成（核心算法强复现） | Qwen3-0.6B q_proj：20 轮交替损失单调收敛（相邻比几何均值 0.899，R-线性形态）；加权损失 RTN 87974→21632（−75.4%），优于朴素 k-means 11.0%；对角 Hessian 近似已声明 |
| 2612.41358 | 量化+正交化使类内高斯特征散布收紧（合成 5 类簇） | 已完成（部分：机制复现） | 类内成对距离：软特征 15.88→量化+正交 1.81（~8× 收紧），"commit to single group"机制成立；端到端混合判别准确率量化组略低——合成设定与论文像素对齐监督不等价，如实记录 |

复现代码：scripts/quantization/<arxiv_id>/（README.md + demo.py + run.log + results.json），共享工具 scripts/quantization/_common.py。环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6），Qwen3-0.6B 权重已在 HF 缓存。所有量化为假量化（数值真实约束到量化网格后参与计算，与 packed-int kernel 数值等价）。2612.39875/2612.41358 为科学计算/3D 视觉论文，用小张量/合成数据做机制级验证；三篇 MoE 论文（40254/40315/40477）用 dense Qwen3-0.6B 逐层模拟"层=专家"结构，均如实声明。部分复现与负面结果（40897 注水、41358 端到端、40738 端到端、39875 量级）均如实记录，未伪造。

## 七、整体分析

**本窗口量化主线："均匀分配是错的"——八篇量化论文全部指向结构感知/功能感知的非均匀资源分配**。GLUQuant（40315）按激活几何给 gate_up/down_proj 分配共享 vs 私有基；KVSteer（40477）按功能反馈在完整配置上搜索跨层精度分配；MacroFit（40738）按点积误差为每行选宏观缩放因子；DuetQ（41241）联合优化码本与分配使 Hessian 重要性进入量化取值；40897 用第一性原理定律论证比特应按 Fisher 曲率注水分配；VECD（40254）在运行时按路由锥动态分配补偿；QTT（39875）与 Group-Splat（41358）则把"表示"本身结构化（张量网络/离散组）以替代比特均匀铺开。与昨日"误差定位"主线互补：昨天回答"误差伤了哪里"，今天回答"资源该怎么分"。

**精度效果**：最突出的是 VECD-MoE 的 KL −48-50% 与 DuetQ 在 2-bit 的端到端优势（三 LLM 一致）；GLUQuant 的 GSM8K 与稠密差距 ≤0.9% 是 2-bit 实用化的标志；40897 的盲测命中（0.486% vs 0.500% 目标，零拟合参数）是本窗口理论预测精度最高的结果。

**压缩倍率**：QTT 的 85×/400×（算子级）与 GLUQuant 的 7.91×（模型级）代表两个极端；The 2KB Token（40502，147 KB→2 KB/token）与 SpecGS（39900）显示系统级压缩仍在刷新显存前沿。

**创新性**：40897 的三项第一性原理定律（统一算术格式、Fisher 注水与决策翻转）理论密度最高，且"1 文件 6 秒复现"的承诺在本仓库得到验证；40315 的"比特按存储位置记账"（共享基 1×、私有基 3× 成本）与 40738 的"约束驱动设计"（硬件 epilogue 约束→16 候选常数搜索）是最具迁移性的方法论贡献。

**可复现性**：8 篇量化全部完成真实代码复现并实际运行——强复现 3 篇（40477 动机、40897 三实验、41241 核心算法）、机制级部分复现 3 篇（40254、40315、39875）、机制复现但端到端负面 2 篇（40738 小模型泛化失败、41358 合成设定不等价）。三个诚实负面/部分结果（40897-C 注水、40738 端到端、41358 端到端）均在 README 与本文如实记录。值得注意的是 40738 的负面恰好印证论文自己的消融结论（对角打分不够、需稠密/块 Hessian），属于"有意义的未复现"。

**非量化三桶**：剪枝 6 篇以视觉 token 剪枝为主（医学/工业/触觉/3D），40712"分数间距改变保留集"是剪枝自由度的新观察；蒸馏 6 篇以 on-policy 蒸馏的机制分析为主（哪些 token 值得监督、soft prompt 防干扰、特权信息成分分解），40267"蒸馏继承隐藏行为"值得安全社区关注；其他 22 篇中 KV 缓存管理/服务（11 篇）仍是最大产出区，41245 RankKV 修正 Matthew 两极分化与38927 RampMeter 治 agentic 亚稳态是服务侧的两个亮点，39962"router 即参数共享模式"是有趣的架构发现。

## 八、检索证据（arXiv 官方 HTML 网页，未使用 API）

- 分类页扫描：cs.LG、cs.CL、cs.CV、cs.AI、cs.AR 的 /list/<cat>/new 与 /list/<cat>/recent（含 cross-lists 与分页），共 96 个列表页快照
- abs 页抓取：2689 篇成功、0 失败；v1 提交时间取自各 abs 页 Submission history
- 语义判定：关键词预筛 271 篇全部人工复核 + 902 篇零命中标题逐条复核（补录 4 篇）
- 归窗：窗口候选 1173 篇（v1∈12-23/12-24/12-25），语义相关 271 篇，排除历史重复 30 篇后新增 42 篇
- 某日零结果判据：截至运行时 arXiv 官方网页未检出（本窗口三日公开相关均非零，无需触发零结果条款）

## 九、证据链接

- 分析所引数字均来自各论文 arXiv 摘要与 abs 页（https://arxiv.org/abs/<id>），量化八篇已读官方 HTML 全文核对具体数字；未逐句核对全文处已在各 tech_analysis.md 标注证据边界。
- 历史去重集合来源：74 个远端 feature/arxiv-daily-* 分支 papers 树中的 tech_analysis.md（老分支 2026-07 路径无类别层级，正则已兼容两种结构）。
