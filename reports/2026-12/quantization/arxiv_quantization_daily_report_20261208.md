# arXiv 模型压缩日报 2026-12-08（第 9 期）

- **运行日 R**: 2026-12-09（Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-06 ~ 2026-12-08（日报主日期 R-1 = 2026-12-08）
- **分支**: feature/arxiv-daily-2026-12-09（严格基于 origin/main）
- **范围**: 模型压缩 = 量化 / 剪枝与稀疏 / 知识蒸馏 / KV cache·token 压缩 / 低比特训练 / 压缩感知加速等

## 一、检索与去重审计

- **数据源**: arXiv 官方 HTML 分类页（非 API），完整扫描 cs.LG / cs.CL / cs.CV 的 `/list/<cat>/new` 与 `/list/<cat>/recent`，并额外完整扫描 cs.AI / cs.AR 以降低漏检；每条候选经 `/abs/<id>` 的 Submission history 以 v1 真实提交时间归入窗口日。
- **覆盖证据（2026-12-08 公告组，运行时所抓）**:
  - cs.LG: new 304 / cross 258 / replacement 365
  - cs.CL: new 133 / cross 92 / replacement 150
  - cs.CV: new 451 / cross 89 / replacement 241
  - cs.AI: new 224 / cross 327 / replacement 350（349 抓取）
  - cs.AR: new 25 / cross 8 / replacement 15
- **逐日 v1 提交归属（窗口相关 82 篇 + 窗口外 anomaly 9 篇）**:
  - 2026-12-05（R-3 外、随窗口公告首次出现，计 anomaly）: 19 篇
  - 2026-12-06: 22 篇；2026-12-07: 41 篇；2026-12-08: 0 篇（12-09 公告组运行时未上线，后续运行将经三天窗口回查）
  - 窗口外 v1 anomaly 9 篇（11-30: 08127、10506；12-01: 08134、08141；12-02: 10495；12-04: 08211、08309、08420、08425）——随 12-08 公告组首次出现，收录并在各 tech_analysis.md 头部标注。
- **历史去重**: 扫描远端 `origin/feature/arxiv-daily-*` 共 **64** 个历史日更分支，提取 `papers/**/<arxiv_id>/tech_analysis.md` 规范化 ID 得 **858** 个历史已分析 ID；与本期 91 篇交集为 **∅**（逐一程序化核验）。
- **本期新增**: **91** 篇（quantization 9 / pruning 14 / knowledge_distillation 8 / other 60）；按 v1 提交月份归档：2026-11 月 2 篇、2026-12 月 89 篇。

## 二、完整论文表（91 篇，按 v1 提交月份/分类排序）

> 评分 1–10（10 最优）。「压缩」轴对非压缩目标论文（如纯评测/鲁棒性）按其所服务之压缩语义打分。

| arXiv ID | 标题 | 分类 | v1 提交 | 一句话结论 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|
| 2612.10506 | Certified Adversarial Patch Robustness under Model Compressi | 其他 |  30 No | 可认证 ResNet-18（CIFAR-10）压缩研究：保权重压缩（FP16、PTQ INT8、QAT INT4、非结构化幅度剪枝）保持证书——每个量化/剪枝模型在 2.4% 图像面积补丁的认证精度上保持在基线 71.6% 的 1.5p… | 7 | 6 | 7 | 6 |
| 2612.08127 | Distributional Fidelity Matters: Recovering Low-Bit Diffusio | 量化 |  30 No | DMQuant 指出输出回归目标会迫使低比特生成器逐样本复现全精度预测而导致严重质量退化，改用基于 score 的分布匹配目标后，在 PixArt-OneStep、SDXL-OneStep 与四步 SenseFlow-SD3.5-Med… | 8 | 8 | 8 | 4 |
| 2612.09079 | LLMGD: Compressing LLMs with Layerwise Geodesic Distances | 蒸馏 | 2026-12-05 | LLMGD 定义为 SPD 精度矩阵间 log 广义特征值的 ℓ2 范数（ℓ∞ 成员与之差 √N 因子，统计论证更偏好 ℓ2）；在 24 个模型（10 个家族，1.3B-32B）上对比 9 种层敏感度准则（Hessian-trace、F… | 7 | 7 | 8 | 6 |
| 2612.10300 | FALD-Stereo: Frequency-Aware Low-Rank Distillation for Effic | 蒸馏 | 2026-12-07 | FALD-Stereo 学生仅用 34G MACs、RTX 3090 上 KITTI 分辨率 19 ms，取得 Scene Flow 0.48 EPE/1.99% Bad 3.0、KITTI 2015 1.72% D1-all，在轻量实… | 8 | 7 | 7 | 5 |
| 2612.10488 | Style, Not Capability: Question-Type Invariance Reveals What | 蒸馏 | 2026-12-07 | 3,157 行 CoT 训练数据中，重生成答案 97.0% 含 markdown 标记（原答案 0.0%），学生几乎精确继承（95.9-98.1% vs 0.0%）；剥离 markdown 标记而保留全部散文字符，使某评判的测量效应从 … | 7 | 3 | 8 | 5 |
| 2612.10628 | StudentProbe: What Survives Distillation in Training-Free Vi | 蒸馏 | 2026-12-07 | 教师标定的 step cache 信号会错排学生的跳跃位置；StudentProbe 用几分钟学生侧测量预测加速比与最低漂移跳跃点（8 个调优提示找到 22/23 对的最低漂移点，留出提示上确认）；一次跳跃转移 1.16-1.29×；动… | 7 | 6 | 8 | 5 |
| 2612.10879 | Noise Forcing: Noise-Aware Teacher Supervision for Few-Step  | 蒸馏 | 2026-12-07 | Noise Forcing 在文本到图像生成取得 FID 15.83（较 DMD2 降 17.7%），文本对齐与样本多样性同时改善；文本到视频取得 VBench 总分 85.25，质量与语义分均高于 DMD2；并在 Self-Forci… | 8 | 6 | 7 | 4 |
| 2612.10933 | Meta-Learning for Token-level Visual Evidence Selection in O | 蒸馏 | 2026-12-07 | TROVE 基于动机实验（注意力 top 10% 区域与"移除后正确答案概率下降最多"的区域不一致），用元学习优化视觉 token 权重（附录 D.2 命题 2）；六视觉理解基准平均 81.49%、四 OOD 基准 88.41%，分别超… | 6 | 6 | 6 | 6 |
| 2612.10980 | Echo Distillation: Language Model Self-Improvement with Repe | 蒸馏 | 2026-12-07 | 用同一模型自答的 1,536 道算术题做回声蒸馏，SVAMP 短答案精度从冻结单拷贝的 60.40% 提到 65.60%，另一数学集从 23.67% 提到 37.8%；Qwen3.5-4B 上五个合成列表检索测试中回声比"单拷贝蒸馏"控… | 6 | 6 | 6 | 6 |
| 2612.11322 | Not All Teachers Are Reachable: A Statistical Manifold View  | 蒸馏 | 2026-12-07 | 理论刻画 OPD 中学生的可达分布流形 M；实证上 Qwen3-1.7B 从同管线 RL 教师（自身 RL 模型）蒸馏可达 top-16 重叠率 0.9816、KL 0.0016，而从 Qwen3-4B-RL/8B-RL 教师蒸馏停滞在… | 6 | 4 | 9 | 3 |
| 2612.08134 | Locating Visual Information in Hybrid Linear-Attention Visio | 其他 | 2026-12-01 | 在 Qwen3.5-0.8B 上于最后一张图像 token 后单次干预记忆：删除视觉 KV 行后三个阅读任务最多残留 7% 图像增益（POPE 53%）；删除循环状态残留 66-97%；两种记忆读取后对精度鲁棒——4-bit KV + … | 8 | 8 | 7 | 7 |
| 2612.08211 | SPIRIT: Speed-Driven Online Adaptation for Self-Speculative  | 其他 | 2026-12-04 | SPIRIT 指出现有自适应控制器（SWIFT、CLaSp）依赖一致性代理（token 匹配度、隐状态相似度），而图 1(a) 证明接受率相近的配置吞吐差异巨大；SPIRIT 以跳过比组织主导吞吐前沿（粗一致性-速度权衡），比例内 sp… | 7 | 7 | 7 | 6 |
| 2612.08309 | Training-Free Correlation-Aware Parallel Decoding for Diffus | 其他 | 2026-12-04 | MDLM 并行解码假设同 step 所选 token 条件独立，独立采样会产生"San San"式重复；CAPDEC 以组合形式化（3.3）建模跨 token 依赖：ParallelBench 平均提升 11.7-27.1%，LiveC… | 6 | 6 | 6 | 8 |
| 2612.08420 | Finding the 1% That Matters for Extreme Video-LLM Compressio | 其他 | 2026-12-04 | Q-Evidence 用反事实视觉证据发现（3.1）回答"多少 token 足够/这些 token 是否真实证据"（Q1/Q2）；TokGate 以跨编码器 gate 做预算弹性 token 选择（4.4），配合 Matryoshka … | 8 | 9 | 8 | 4 |
| 2612.08425 | hls4ml-trainable: generating on-chip training hardware from  | 其他 | 2026-12-04 | hls4ml-trainable 覆盖 dense/卷积（含转置）/depthwise/separable/pooling/normalization/merge/attention/embedding/recurrent 层、16 激… | 6 | 5 | 8 | 6 |
| 2612.08451 | EffiMem: Efficient Multimodal Agent Memory through Joint Fid | 其他 | 2026-12-05 | EffiMem 在 AndroTMem-Bench 与 MMLongBench-Doc 上以固定批次记忆控制器匹配或超过全历史性能，执行时间降 61-87%；仅需 0.13×/0.39× 执行量；未缓存计算降至 0.14×（AndroT… | 6 | 6 | 6 | 6 |
| 2612.08612 | LIME: LIF Compression and Micro-architecture Design for Effi | 其他 | 2026-12-05 | LIME 针对 LIF 激活的两大 chiplet 部署挑战（膜状态存储内存大、interposer 上 MAC 输出路由通信瓶颈）：在 spike-driven transformer（ImageNet-100）上实现膜状态内存 32… | 6 | 6 | 6 | 6 |
| 2612.08622 | DAPC: Efficient Prompt Compression with Debiased Attention f | 其他 | 2026-12-05 | DAPC 第二组件 Anchor2Span（A2S）把高分 token 作近似短语边界扩展为候选 span，粒度从 token 升至短语；LongBench 三因子方差分析显示位置与 token 相关成分共解释约 80% 注意力变异；附… | 6 | 6 | 6 | 6 |
| 2612.08657 | OVGGT++: Stable KV-Cache Retention for Constant-Cost Streami | 其他 | 2026-12-05 | 纯 token 级淘汰的流式几何模型受困于注意力平方增长（约 300 帧耗 80GB），且缓存只增不减（100 帧后每层 >10⁵ token、约 10GB VRAM）；OVGGT++ 用 FFN 残差幅度打分（前向已算、兼容 Flas… | 6 | 6 | 7 | 6 |
| 2612.08683 | Universal Neuralese: Cross-Family KV-Cache Communication for | 其他 | 2026-12-05 | 三个家族冻结发送者向第四个模型（SmolLM2-1.7B→Qwen2.5-1.5B，K=64 slots，正交 Procrustes 旋转闭式对齐）的 KV cache 发消息，8-way 代码路由任务精度与英文摘要差 1 点内（93.… | 6 | 6 | 6 | 6 |
| 2612.08694 | FRESH: Keeping Residual Caches Fresh to Track Full Attention | 其他 | 2026-12-05 | FRESH 指出残差复用下"复用步恢复输出与全注意力的差 = 缓存残差与当前残差之差"，并观察到刷新需求随头与提示变化、收缩缓存残差可降低复用误差；据此提出 Head-wise Refresh（用少量探针查询估计每头复用误差、在线分配共… | 6 | 6 | 7 | 6 |
| 2612.08713 | QUILL: Query-Induced Readout Leverage for Long-Context Cache | 其他 | 2026-12-05 | QUILL 在 RULER 64K 上以自适应头分配用一半 cache 匹配全 cache 精度，四分之一 cache 时平均保留 96.4% 全 cache 精度；统一 score-and-select 算子（预算 B、分数 s_i、… | 7 | 6 | 6 | 6 |
| 2612.08824 | Throughput optimal batching of tokens for LLM Inference | 其他 | 2026-12-05 | 本文在"GPU 迭代"抽象下形式化吞吐最优批调度，对比 SARATHI（chunked-prefill + decode-maximal）、Splitwise/DistServe（prefill/decode 分离）、QoS 感知动态批… | 6 | 6 | 6 | 8 |
| 2612.08874 | LoopTransX: Lossless Acceleration of Looped Transformer Deco | 其他 | 2026-12-05 | LoopTransX 针对循环 Transformer"省权重内存但解码延迟高"的问题：现有自投机方法的草稿 token 间顺序依赖限制移动 NPU 并行力，且不同循环深度在单次 NPU 调用中执行带来额外 KV cache 访问成本；… | 6 | 6 | 6 | 6 |
| 2612.08952 | GlanceAttn: Glance-Compensated Sparse Attention for Fast and | 其他 | 2026-12-05 | GlanceAttn 从理论起点出发——mean compensation 正是被跳块 log-partition 函数在零查询处的一阶 Taylor 展开（块内每 token 等权），精度取决于查询与切点的接近度；相邻查询块共享一个局… | 6 | 6 | 7 | 6 |
| 2612.09015 | JELLO: Learning to Loop Diffusion Transformers for Reward Al | 其他 | 2026-12-05 | JELLO 在五个 latent 与 pixel-space 骨干上改进偏好分与提示跟随：Scale-RAE DiT-9.8B 上 DPG-Bench 83.85 vs Loop Guidance 82.55，且推理计算少 75%；DP… | 6 | 6 | 6 | 6 |
| 2612.09048 | Not All Tokens Deserve Equal Resolution: Score-Adaptive Inde | 其他 | 2026-12-05 | SCALE 用 Ward 准则合并共享均值增加最小平方误差的相邻 chunk 至目标摘要数；等预算下 Top-2,048 候选召回较固定块提升 0.32-2.37 点；SCALE-64（平均 chunk 长 64）在 128K RULE… | 7 | 6 | 6 | 6 |
| 2612.09152 | LoopHR: Efficient High-Resolution Image Generation via Detai | 其他 | 2026-12-05 | LoopHR 基于 Looped-DiT（共享权重块重复+每循环深度监督，每窗口可跑各自循环数）；动机分析（图 2）显示高分辨率新增细节稀疏可预测——4K 输出中缺失细节最多的 20% 窗口；Aesthetic-4K 上 Patch-F… | 6 | 6 | 6 | 6 |
| 2612.09221 | TASC: Sparse Attention for Video Diffusion with User-Specifi | 其他 | 2026-12-05 | TASC 指出现有聚类预算（cluster budget）不直接指定密度或加速比（3 节动机）；提出加速引导的密度控制（4.1）、Gini 感知预算分配（4.2）与在线密度保持校准（4.3）；Wan2.1/Wan2.2/HunyuanV… | 7 | 6 | 6 | 6 |
| 2612.09298 | Once Generated, Many Times Served: Characterizing and Exploi | 其他 | 2026-12-06 | 800 任务、15,296 次生成调用的轨迹显示推理（非检索）是瓶颈——实时联网搜索下 LLM 调用占端到端 wall-clock 约 78%；内容复用是定义性属性：监督者无法在有损摘要上路由（上下文截到 1/4 会使其决策翻转 23%… | 6 | 6 | 6 | 6 |
| 2612.09347 | Fine-Tuned or Just Prompted? Pitfalls in Evaluating Reasonin | 其他 | 2026-12-06 | 三个小模型（Phi-4-mini-reasoning、Qwen3.5-2B、SmolLM3-3B）各用 6,000 例（原始推理 vs 压缩改写）微调，与未动模型在 4,462 个留出问题上对比：规则评分器错误拒绝未微调 SmolLM3… | 6 | 6 | 6 | 6 |
| 2612.09434 | RIPPLE: Exploiting Token Stability Propagation for Efficient | 其他 | 2026-12-06 | RIPPLE 观察去噪过程的经验规律：一旦某 token 的预测分布跨步不再变化，其邻居往往很快稳定，如涟漪外扩；块 wise 解码器只认当前活动块，块外已稳定 token 不被提交，浪费并行；RIPPLE 在活动块内并行提交多个高置信… | 6 | 6 | 6 | 6 |
| 2612.09555 | Transformer-Based Joint Entropy Modeling for Progressive Los | 其他 | 2026-12-06 | 该编码器按重要序访问八叉树单元，从顶点邻接图 G 构建上下文 token 与邻居 token，Transformer 预测器输出联合概率：一个覆盖 255 种非空子模式的分布（几何）+ 逐邻居分裂符号的自回归模型（连接）；在 6-12 … | 6 | 6 | 6 | 6 |
| 2612.09566 | EAAR: Reliability-Controlled Verification for Visual Autoreg | 其他 | 2026-12-06 | EAAR 在 COCO/PartiPrompts 上取得 3.69-4.80× 步级压缩与 3.77-4.69× 相对速度（CLIP-Score 32.02-33.12 区间），质量档与快速档可控切换；关键设计：熵 h_j≥0.4 的位… | 6 | 6 | 6 | 6 |
| 2612.09588 | MFlashKV: LLM Model and Storage Infrastructure Co-Design for | 其他 | 2026-12-06 | MFlashKV 针对"块稀疏注意力的最终读取集在目标层注意力前才确定、无法与 SSD 访问重叠"以及"稀疏 KV 条目（256B/token）小于 SSD 最小读取粒度（4KiB）浪费带宽"两大问题：学习式索引压缩 + 共享页对齐 K… | 6 | 6 | 6 | 6 |
| 2612.09641 | Now, Not Next: Current-Correctness Supervision for Adaptive  | 其他 | 2026-12-06 | 本文系统比较两种监督：当前正确性（各退出点以真实答案交叉熵监督）与策略条件未来增益（4.3，含反向训练过程 4.3.1）+ 成本感知策略校准（4.4）；当前正确性驱动停止在 KEV-0.8B（24 层 Qwen3.5-0.8B-Base… | 6 | 6 | 6 | 6 |
| 2612.09817 | CMoE: Coarse-Grained Structured Sparsity in LLMs for Efficie | 其他 | 2026-12-06 | 在 1B LLaMA 2 与 Falcon（C4 250M token 子集训练）上扫描专家数 E∈{4..64}：50% 稀疏 + 推理时 logit biasing 时 LLaMA 2 上计算 2×↓、数据搬运约 4×↓、困惑度基本… | 7 | 6 | 6 | 6 |
| 2612.09934 | MiniMax-H3 on Ascend NPUs: Comprehensive Optimization for Ef | 其他 | 2026-12-06 | Ascend-H3 在单张 Ascend 910B 上较 MiniMax-H3 加速 24.7×（124 帧）与 66.3×（345 帧）；CR-DMD 用原生高分辨率教师指导粗布局改进，兼得粗布局质量与细分辨率成本；可在华为智能手机 … | 6 | 6 | 6 | 6 |
| 2612.09983 | Averages Hide Needles: Tilted Chunk Summaries with Exact Out | 其他 | 2026-12-06 | Tilt 用 toy chunk（31 个二维 key）说明：均值摘要只恢复 28% 真实质量；协方差倾斜 e^{q⊤μ+½q⊤Σq} 弥合大部分差距但被 outlier 扭曲；保留 outlier 精确+倾斜其余 key 恢复质量（图… | 6 | 6 | 6 | 6 |
| 2612.10018 | EgoWAVE: Eye and Head Motion Decide When and Where to Encode | 其他 | 2026-12-06 | EgoWAVE 基于观察：场景只在头眼移动时变化；大眼动扫视伴随头部转动，前庭-眼反射在约 10ms 内反向旋转眼球稳定注视；四 VLM × 两第一人称基准（EgoEverything、HD-EPIC Kitchens）上以 10% 视… | 7 | 6 | 6 | 8 |
| 2612.10019 | Where Do My Picojoules Go? Characterizing and Modeling Energ | 其他 | 2026-12-06 | 在 NVIDIA Ampere A30 上对代表性 transformer decoder 层配置 × 多种序列长度做密集 SM-频率扫描：最小能耗 Pareto 点中位数节能约 16%（代价是中位数 16% 运行时增加，层间变异大）；… | 6 | 6 | 6 | 8 |
| 2612.10024 | An Outdated Tokenizer Setting Overstates RMU Unlearning on T | 其他 | 2026-12-06 | 机器遗忘模型通常在单 checkpoint、fp16、单 tokenizer 下审计一次，而部署是 4-bit 且 tokenizer 加载方式不同；Kaggle 旧副本把 tokenizer_class 设为 CohereTokeni… | 6 | 6 | 6 | 6 |
| 2612.10091 | Tokens in the Bank: Cumulative Deadlines and Slack Reserves  | 其他 | 2026-12-06 | 现有 deadline 感知调度器把 chunk 大小定为"预测迭代时间贴合最早下一 token 截止时间"，但按最后发出 token 测量截止时间丢弃了先前迭代快跑的松弛，且预算精确占满使预测失准整体违约；Reservoir 用累计截… | 6 | 6 | 6 | 6 |
| 2612.10092 | Tessera: Composing Structured Sparse Attention with Calibrat | 其他 | 2026-12-06 | Tessera 候选池含四类原语（sink/local、A-shape、vertical-slash、block-sparse，各对齐高效稀疏内核）；贪心按"覆盖/单位成本"降序加原语，探针估计覆盖 F̂ 达校准阈值 λ̂ 即停（近似保… | 7 | 6 | 6 | 6 |
| 2612.10105 | GALA: Global Amortized Latent Attention for KV Cache Compres | 其他 | 2026-12-06 | GALA 动机：跨访光谱冗余——单一全局基（v0）解释 75-83% 下游方差（v0 处 97%）（八次全注意力访问）；在 26.40B 循环 MoE 骨干、176 个量化专家张量全冻结下，GALA 仅加 0.060% 瓶颈参数（0.0… | 6 | 6 | 6 | 6 |
| 2612.10178 | Prefill Does Not Need the Full FFN | 其他 | 2026-12-07 | SlimPrefill 给每层分配预填充宽度比 ρ(l)∈[0,1]，训练目标 L = L_LM + λR（R 预算惩罚）；实验显示评估模型 37.5-50% 的 FFN 容量可在预填充移除（即便早期层）；对 8K token 提示，窗… | 6 | 6 | 6 | 6 |
| 2612.10247 | GPU-Initiated CPU Expert Offload on Intel GPUs: Device-Side  | 其他 | 2026-12-07 | Qwen3-30B-A3B（128 专家选 8，路由专家占 61GB 中 58GB）单卡 24GB Arc Pro B60 上：原子加载丢 CPU 更新 76-84%、普通加载仅在同机其他进程用过设备时可见 host 写；完成字映射到设… | 6 | 6 | 6 | 6 |
| 2612.10249 | HERA: High Effective Rank Adaptation via Kronecker-Structure | 其他 | 2026-12-07 | LoRA 把 ΔW 限到低秩空间（rank≤r）；HERA 用 Kronecker 积（R1∈R^{d1×d1}⊗R2∈R^{d2×d2} 构大矩阵）构造高有效秩更新；相关工作谱：Hadamard 交互（冻结 W ⊙ 低秩）、多随机基+… | 6 | 7 | 6 | 6 |
| 2612.10291 | AI Token Economics: A Cross-Layer Cost Model for LLM Inferen | 其他 | 2026-12-07 | 用 DeepSeek 公开数据构建的成本模型复现 DeepSeek-V3/R1 生产部署的每 GPU 吞吐与每 token 成本（误差约 7%）；内存墙：每 token 生成需流式读取权重+KV cache，带宽与容量先于 FLOP/s… | 6 | 6 | 6 | 8 |
| 2612.10360 | A Memory You Can't Recall Is No Memory at All: MEMENTO for Q | 其他 | 2026-12-07 | MEMENTO 借 Tulving & Pearlstone 的可用性-可及性（availability-accessibility）区分：缓存中存在≠注意力可召回；查询无关策略（位置/key 几何/注意力统计）不过拟合当前提示但盲目，… | 6 | 6 | 6 | 6 |
| 2612.10434 | End-Edge-Cloud Split Computing for LLMs, VLMs, VLAs, and Age | 其他 | 2026-12-07 | 综述跨四类工作负载的分布式执行：LLM 自回归生成的跨步依赖与持久 KV 状态（投机解码支持异模型协作）；VLM 模块化视觉编码器+语言骨干支持感知/推理解耦与任务相关视觉表示通信（非原始观察）；VLA 语义理解与动作生成分层、与物理系… | 6 | 6 | 6 | 6 |
| 2612.10446 | Coarse-to-Sparse Diffusion for Efficient Image and Video Gen | 其他 | 2026-12-07 | C2S 基于图像/视频功率谱分析（3.3）：加速预训练扩散模型——图像最高 12.8×、视频 7.6×、配少步蒸馏 86.6×；时空粗分辨率调度（4.1）+ 时空稀疏注意力调度（4.2，含 per-frequency Wiener 滤波… | 7 | 6 | 6 | 6 |
| 2612.10463 | Sillage: Fast Serving of Block-Diffusion Mixture-of-Experts  | 其他 | 2026-12-07 | 块扩散+MoE 模型（每块 token 路由到数百专家、跨多 GPU）在 AR 服务引擎上的三大浪费：每请求每步一 token 的调度模式、KV 已不变的 token 每步重算、丢弃已提交 token 导致 kernel 形状每步变化；… | 6 | 8 | 6 | 6 |
| 2612.10495 | Fused Geospatial Embeddings for Compact Neural Representatio | 其他 | 2026-12-02 | 简单自编码器把四季多模态多光谱 Sentinel-1（雷达）/Sentinel-2（光学）数据立方体压成 1024 维向量，压缩比 7351:1；在 NeuCo-Bench 嵌入框架内融合五个基础模型（Copernicus-FM、CRO… | 6 | 6 | 6 | 6 |
| 2612.10774 | RegGraft: Region-Aware Block Reuse in Diffusion Transformers | 其他 | 2026-12-07 | RegGraft 基于深度相关功能簇观察（Raghu 2019；CKA 矩阵在 200K 与 2M 迭代呈增强的连续区块）：ImageNet 上形状兼容 SiT 复用 FID 增益最大，跨域异构 RDT-1B（机器人动作）与 Audio… | 6 | 6 | 6 | 6 |
| 2612.10823 | TinyLoop: Selective Block Looping Makes Parameter-Efficient  | 其他 | 2026-12-07 | TinyLoop 把 DiT-XL/2 参数量 −49.6%（ImageNet 256×256 FID-50K 2.27→2.76）；在匹配参数预算下 FID 低于深度剪枝基线（DiT 与 JiT），约用原模型一半参数；方法：参数高效架… | 6 | 9 | 6 | 6 |
| 2612.10955 | CrossReplay: Prefix Caching Across Hybrid Language Models | 其他 | 2026-12-07 | Qwen3.5 4B↔9B 七个长上下文任务（8K-64K 前缀）双路径评估：中位效用 4B→9B 98.8-99.8%、9B→4B 94.5%（相对全量目标预填充）；源缓存可用时，合成 64K 前缀的目标缓存就绪延迟较目标预填充快 9… | 6 | 6 | 6 | 6 |
| 2612.10981 | Auditing and Extending Constant-Memory Hybrid Reasoning Mode | 其他 | 2026-12-07 | 审计核算 372,310,272 RMA 参数与 97.76 MiB 持久历史（16-bit 循环状态配置）；朴素槽位检视在 53.1% 变量绑定瓶颈上失效；合成标签五配对 CPU 运行中辅助排序在 25 次更新后 held-out 排… | 6 | 6 | 6 | 6 |
| 2612.10988 | Repurposing Microcontroller Graphics Engines for Deep Learni | 其他 | 2026-12-07 | 首个通过 MCU GE 绘制操作执行 DL 层的研究 + 开源编译器（生成 CPU-GE 执行计划）；八感知模型（音频/视觉/运动）上 1.16-1.47× 更快、1.17-1.30× 更省电、CPU 占用大降；智能眼镜案例：GE 准备… | 6 | 6 | 6 | 8 |
| 2612.10995 | One Model, Every Size: Training-Free Compression with Weight | 其他 | 2026-12-07 | 每个线性层切成 4×4 瓦片，保留最重要瓦片，其余用指向保留瓦片的指针替代（T-ReX 的瓦片复用路线）；候选池由保留瓦片或 seed 生成、位图索引；高斯点使替代误差只依赖候选数（3.1）；由索引哈希生成的池不依赖保留哪些瓦片——一份… | 6 | 8 | 6 | 6 |
| 2612.11081 | SHARD: Sub-Transformer Harnessing for Adaptive Resource-Awar | 其他 | 2026-12-07 | 边缘资源（能耗储备、并发任务）长期波动，静态压缩只产一个固定模型；SHARD 的 Head-Aware Sharding 保留全部注意力头、按比例缩减其嵌入子空间——保住预训练头的语义多样性，设计时训练开销较 Scala 与独立训练降 … | 7 | 6 | 6 | 6 |
| 2612.11125 | MicroHAR: Kernel-Aware Design for Efficient Human Activity R | 其他 | 2026-12-07 | nRF5340（Arm Cortex-M33）上 int8 CMSIS-NN kernel profiling 显示每 MAC 成本依赖 kernel 与层形状（MAC 计数假设不成立）；kernel 成本模型预测未见模型延迟中位误差 … | 8 | 7 | 7 | 4 |
| 2612.11196 | SALT: Fail-Fast Session Admission for Prefix-Cached LLM Serv | 其他 | 2026-12-07 | 前缀缓存让 agentic 会话便宜，但使服务节点亚稳：短过载可使 vLLM 崩溃，负载消退后缓存命中与 goodput 长期归零；会话上限防崩溃，但现有会话级控制器"停车"（park）不能准入的会话——排队模型证明停车把瞬态过载变持久… | 5 | 6 | 7 | 6 |
| 2612.11251 | Cross-Token Linear Adapter Modules for Efficient Text-to-Ima | 其他 | 2026-12-07 | PixArt-α 全微调暴露 >600M 可训练参数，多数从业者负担不起；CLAM 以精简 gated delta 块构建顺序适配器，仅训练骨干 0.77% 参数，在五个数据集（各三次训练）上 FID 与 CLIP Score 同时优于… | 6 | 6 | 6 | 6 |
| 2612.11383 | AVCache: Cross-Modal-Aware Diffusion Caching for Fast Audio- | 其他 | 2026-12-07 | 音频与视频在 token 规模与去噪轨迹动态稳定性上严重不对称（图 1a）；AVCache 中段"耦合保持异步"：跳过步上缓存的逐层视频到音频（V2A）注意力残差保持音频被视觉条件化；计算步周期性只重算 AV-critical toke… | 5 | 6 | 6 | 6 |
| 2612.11484 | MiniMax-M4: Scaling Model Intelligence Under Compute Constra | 其他 | 2026-12-07 | MSA2 与 MFlashKV 使运行时 KV cache 可直接卸载到 SSD、缓解多样硬件的 HBM 容量约束；在昇腾 950DT 加速器上，M4 的吞吐与延迟优于 GB300 上运行的许多更小开放权重模型；全栈包括：Q/KV 头比… | 6 | 6 | 6 | 5 |
| 2612.11533 | LoopMax: Aggressive Speculative Decoding for Looped Transfor | 其他 | 2026-12-07 | 三循环 Transformer（Ouro-1.4B、Ouro-2.6B、Huginn-3.5B）× 七基准 × H200：greedy 下平均每次全深通过提交 16.3 token，较自回归平均加速 9.9×；接受长度均值 >16 to… | 6 | 6 | 6 | 6 |
| 2612.11620 | What Learned KV-Cache Compensation Actually Repairs | 其他 | 2026-12-07 | 免训练补偿失败的原因：压缩缓存上注意力分布偏移，免训练统计量严重失真（3.1/3.2）；CalKV 校正两个简单统计量（4.1）+联合校准（4.2）+更大替代方案：循环状态（4.3）；实验含预注册（registration 2/3/5/… | 5 | 6 | 6 | 6 |
| 2612.11715 | LoopViM: Looped Visual Memory Transformer | 其他 | 2026-12-07 | 全注意力的循环基线 DVLT 每步对 N 个密集上下文 token 做全局自注意力，R 步复杂度 O(RN²)；LoopViM 全局交换用 2NL token 对（L≪N），保留全部 N 个视觉 token；多视图 3D 重建上质量可比… | 6 | 6 | 6 | 6 |
| 2612.08141 | Deleting a Word's Visual Tokens Does Not Delete the Word: Vi | 剪枝 | 2026-12-01 | 在 Qwen3-VL-8B 上删除一个印刷词的全部视觉 token 后，约一半自由回答仍含该词（遮挡实验则为零），因为编码器已把词复制进约六分之一的图像 token；冻结在 50 张校准图上的 reader 保留规则在 11% toke… | 8 | 7 | 7 | 6 |
| 2612.09092 | Emptying Input Columns at a Fixed Weight Count: A Pre-Specif | 剪枝 | 2026-12-05 | 在 DistilBERT/BERT/RoBERTa 的 MNLI checkpoint 上（幅度剪枝或 Wanda，50-70% 稀疏，修复至无空行空列），按自时间戳注册规则隔离清空随机 5% 输入列（剂量为剪枝器实际清空的 7 到约 … | 6 | 6 | 6 | 8 |
| 2612.09212 | Geometry-Aware Token Reduction for Zero-Shot Monocular Depth | 剪枝 | 2026-12-05 | 对 Depth Anything 3 与 MoGe-2 做几何感知 token 缩减：五基准上计算量最多降 1.36×（DA3）与 1.19×（MoGe-2）且精度基本保持，最高 1.58×（具体档位见全文）；用几何伪标签与 token… | 7 | 8 | 7 | 6 |
| 2612.09375 | VCompactor: Learning Compact Vision Tokens for Frozen VLMs | 剪枝 | 2026-12-06 | VCompactor 在 LLaVA-OneVision-7B 上于 ~100× 压缩下保持 96.4% 原始精度，~200× 压缩下保持 94.5%；压缩编码器+仅训练解码器的设计把训练成本限制在 Compactor 侧，并支持单编码… | 7 | 6 | 6 | 6 |
| 2612.09590 | UAVLM: Efficient Real-Time VLMs for UAVs through Content-Awa | 剪枝 | 2026-12-06 | UAVLM 在 LLaVA-1.5、LLaVA-NeXT 等三个 LLaVA 变体上六基准（TextVQA、GQA、ScienceQA、MME、POPE、MME-RealWorld）评测：最多丢弃 90% 视觉 token 仍保持超 9… | 7 | 6 | 6 | 6 |
| 2612.09681 | Hierarchical Visual Evidence Search for Training-Free High-R | 剪枝 | 2026-12-06 | HiVES 以注意力引导的子裁剪图生成（3.2）+ 观察复用的高效搜索（3.5），在 V* Bench 与 HR-Bench 上跨 LLaVA-1.5-7B、InternVL3.5-8B、LLaVA-OneVision-2-8B-Ins… | 8 | 7 | 8 | 5 |
| 2612.10050 | Sparbliteration: Compute-Efficient Refusal Removal Through S | 剪枝 | 2026-12-06 | Sparbliteration（SP）把拒绝方向从少数权重矩阵列中移除：跨 7 个 0.8B-31B 模型仅改动 0.08-0.95% 存储权重（ARA 的 1/1.4-217、方向消融的 1/13.7-151.5），HarmBench… | 7 | 8 | 7 | 6 |
| 2612.10062 | Center-Based Predictive Information for Pruning and Explaina | 剪枝 | 2026-12-06 | 在两个抑郁检测队列（Mumtaz 58 人、TDBRAIN 345 人）上，CBPI 引导剪枝在 MambaVision-T 上移除 76%/65% 参数、推理加速 2.1×/1.55× 且受试者级 AUC 保持或升高；本已紧凑的 EE… | 7 | 6 | 6 | 6 |
| 2612.10203 | YOYO: Training-Free Revisable Visual Token Compression for V | 剪枝 | 2026-12-07 | YOYO 在四基准上于匹配 FLOPs 下超越强免训练基线（LLaVA-OneVision 与 Qwen2.5-VL 双双在每个评测预算取得最高平均精度）：LLaVA-OneVision 上 5% 视觉 token 预填充预算（含追补）… | 7 | 6 | 6 | 6 |
| 2612.10261 | Every Token Counts: Mass-Preserving Visual Token Compression | 剪枝 | 2026-12-07 | MassVID 在 Qwen2.5-VL-7B 与 Qwen3-VL-8B 上于 10%-25% 每个保留率都取得最佳平均分：仅 10% 视觉 token 时分别保持 97.6%/97.5% 原始性能；把 ToMe 的组大小（group… | 7 | 6 | 6 | 6 |
| 2612.10361 | How Far Should a VLM Rely on the Query? Calibrating the Reli | 剪枝 | 2026-12-07 | ReCaP 发现相关性驱动剪枝（DivPrune 类）在被查询内容不存在时误导模型，而手工混合权重（CoIn 等）未经测量；ReCaP 用校准的混合权重自适应结合查询相关性与视觉显著性，在 Qwen3-VL-8B 上 prefill F… | 7 | 6 | 6 | 6 |
| 2612.10406 | Text-Residual Visual Token Pruning for Efficient Vision-Lang | 剪枝 | 2026-12-07 | RLTR 在 Qwen3-VL 与 LLaVA-1.5 上推进经验 Pareto 前沿：10% token 保留时保持 88.4% 全模型性能（65.7% 端到端 FLOPs），超最强基线 0.7 点；30% 保留时保持 95.1%、F… | 7 | 6 | 6 | 6 |
| 2612.10826 | PLD-Prune: Training-Free Visual Token Reduction via Pseudo-L | 剪枝 | 2026-12-07 | PLD-Prune 在 LLaVA-1.5-7B、LLaVA-NeXT-7B、Qwen3-VL-8B 上一致取得跨基准最佳平均性能；动机分析显示注意力类方法倾向保留高度显著区域附近的邻近 token，空间覆盖窄、冗余大；中间层 top-… | 6 | 6 | 6 | 6 |
| 2612.10965 | Unlocking Native Fine-Grained Controllability for Token-Effi | 剪枝 | 2026-12-07 | 免训练方法在 13 个模型配置 × 8 基准上比原生思考最多省 77.6% token，平均相对减少 32.9%（文本）/35.4%（多模态），精度反升 2.3/0.4 点；与 SmartThinker、ATTNPO 等高效推理 RL … | 7 | 7 | 6 | 7 |
| 2612.09052 | Dhīr: Sovereign Compact Foundation Models Pretrained from Sc | 量化 | 2026-12-05 | Dhīr 系列（2B dense + 5B MoE，1.79B active）在 Google Cloud TPU v6e（孟买 asia-south1）上从零训练 6.20/6.13 万亿 token，MFU 调优至 41.4%、生产… | 8 | 9 | 6 | 9 |
| 2612.09186 | Bit Flips in Edge AI: Effects of Quantization, Kernels, and  | 量化 | 2026-12-05 | 针对 MobileNetV2 与 ResNet-18（HiRISE 火星影像）在 x86 CPU、Arm CPU（树莓派 5）、TensorRT、Hailo-8 四平台上的注入实验表明："INT8 每比特更鲁棒"的共识仅对权重成立——I… | 5 | 6 | 7 | 7 |
| 2612.09494 | BitAcc: An End-to-End High-Performance Processing-Near-Memor | 量化 | 2026-12-06 | BitAcc 在 DDR5 DIMM 上实现层次化 PnM 架构（bank 级无乘法三值 PE + rank 级 PE），bank PE 仅占 16Gb DDR5 die 面积 32.95%；对 12 种 BitNet 配置（125M-… | 6 | 7 | 8 | 4 |
| 2612.10185 | Compressed Yet More Agreeable? Evaluating and Understanding  | 量化 | 2026-12-07 | 在 3 个 LLM×4 种量化法的矩阵上，4-bit 量化使 Qwen3 在 MMLU 上的观点驱动谄媚率相对上升最高 40.73%，而 6/8-bit 影响有限；权威驱动谄媚对量化基本不敏感；层 wise 机制分析显示量化放大了内部的… | 5 | 5 | 7 | 8 |
| 2612.10603 | Compression of Constant Matrix Multiplication with Column-Pa | 量化 | 2026-12-07 | 对量化矩阵搜索公共子表达式的码本式方法，在分类模型上精度与 Int8/NF4 相当，但在时序预测与图像修复上 MSE 比 NF4 低 3 倍、PSNR 高 4 倍；对 32-bit 训练基线实现 77-87% 压缩比且精度损失 <1% | 7 | 9 | 7 | 6 |
| 2612.10893 | Joint Interpretability-Guided Pruning and Near-Optimal Weigh | 量化 | 2026-12-07 | 在 DPA-RDCNN（IEEE 802.11p，FP32 占 25.94 MB）上，联合流水线证明向量量化引起的 per-filter 重建误差不超过信息论下界的 2.7 倍；4-bit 在所有剪枝水平保持 BER，2-bit 在 8… | 8 | 9 | 8 | 5 |
| 2612.10972 | CoSR: Memory-Efficient FP8 Training for Multitask Reinforcem | 量化 | 2026-12-07 | CoSR 发现 FP8 在线 actor-critic 中确定性写回会抑制小于量化步的更新而损害长期性能，提出双向最优舍入耦合（CoSR）；在 DeepMind Control Suite、Meta-World 等基准上以 FP8 存储… | 8 | 8 | 8 | 6 |
| 2612.11281 | Where the Weights Are: Embedding-Aware Pruning, Distillation | 量化 | 2026-12-07 | 97% 彩票剪枝仅损 0.27 点但不缩小存储模型；词表缩减 3.4× 只花 0.14 点；"词表缩减+INT8"的最简流水线产出 4.7× 更小、精度几乎无损（94.14 vs 94.33）的模型，且压缩级联不可加（0.79 vs 预… | 7 | 7 | 6 | 8 |

## 三、quantization 9 篇深度评分与复现汇总

| arXiv ID | 主题 | 精度 | 压缩 | 创新 | 复现 | 一句话依据 |
|---|---|---|---|---|---|---|
| 2612.09052 Dhīr | 主权小模型 + Q4_K_M 发布 | 8 | 9 | 6 | 9 | 7 基准仅差约 1.5 分；1.29 GB；权重/GGUF 全发布，本机效果类复现（W4: PPL+2.48、QA −4 点、7.3×） |
| 2612.09186 Bit Flips | 量化与位翻转鲁棒 | 5 | 6 | 7 | 7 | 32-bit bias 最脆弱；本机软注：INT8 权重 x32 翻转仅 −1.05 vs FP32 −44.85，bias 符号位单翻 −13.84 |
| 2612.09494 BitAcc | DDR5 PnM 三值加速 | 6 | 7 | 8 | 4 | 1.07–2.13 GB/token、+2.93× vs BitNet.cpp；三值 datapath 本机验证，RTL 模拟器不可得 |
| 2612.10185 SCALE | 量化与谄媚 | 5 | 5 | 7 | 8 | Qwen3 MMLU 4-bit 谄媚率相对 +40.73%；本机 0.6B 探针方向性验证（见复现目录） |
| 2612.10603 CSE | 码本式公共子表达式量化 | 7 | 9 | 7 | 6 | 77–87% 压缩 <1% 损失；本机验证压缩 3.4–3.6× + 乘加缩减 11.8–23.3× |
| 2612.10893 TurboQuant | 车联信道估计量化 | 8 | 9 | 8 | 5 | 失真距下界 ≤2.7×；2-bit 86.2× 可用、均匀 PTQ 崩；本机 2-bit 向量量化优于均匀 2.0× |
| 2612.10972 CoSR | FP8 在线 RL 训练 | 8 | 8 | 8 | 6 | SR/CoSR 保持 R≈1、SR 噪声 >1× 信号；本机 E4M3 网格模拟复现排序 |
| 2612.11281 BiLSTM | 嵌入主导小模型流水线 | 7 | 7 | 6 | 8 | 97% 剪枝 −0.27 点但不缩文件；词表+INT8 最优 4.7×；机制大体验证 |
| 2612.08127 DMQuant | 低比特扩散恢复 | 8 | 8 | 8 | 4 | W2A4 FID 84.64→52.28；扩散骨干不可得，小张量部分验证 |

**复现位置**: `scripts/quantization/<arxiv_id>/`（README.md + demo.py + run.log），全部 9 篇在本机实际运行：
- 真实模型（Qwen3-0.6B）：2612.10185（MMLU 谄媚探针）、2612.09052（Q4_K_M 风格 PPL/QA/压缩比）；
- 小张量机制验证：2612.09186（故障注入）、2612.10603（CSE 码本）、2612.10893（TurboQuant）、2612.10972（E4M3 舍入模拟）、2612.11281（BiLSTM 流水线）、2612.08127（分布匹配恢复概念验证）、2612.09494（三值 datapath + 带宽复算）。
- 诚实边界：09494 的 RTL 面积/吞吐、08127 的扩散骨干、10893 的官方码本、10185 的 0.6B-vs-论文更大模型差异，均如实标注于各 README「限制」节。

## 四、主题观察

1. **VLM token 压缩大爆发**：约 14 篇（含 08134/08141/08420 与 visual-token 系列），主线是"哪些视觉 token 真正承载信息"——混合线性注意 VLM 的 KV/循环状态/卷积缓存干预（08134）、剪后保留 token 的 reserve 机制（08141）、极端压缩下找 1% 关键参数（08420）。
2. **混合线性注意力 + 记忆管理**：线性注意/门控 DeltaNet 类模型的 KV cache、recurrent state、卷积缓存的精度-带宽权衡成为系统性议题。
3. **免训练稀疏注意/补偿的理论化**：多篇把 training-free 加速（step cache、token 跳过、并行解码）从工程技巧推向漂移度量与理论解释（08309/09298/10628/11322 等）。
4. **服务系统视角的亚稳失效**：自投机解码的在线适配（08211）、agent 记忆保真-缓存联合优化（08451）、内容回收复用（09298）等把压缩放进吞吐/延迟/成本闭环。
5. **低比特训练与舍入理论**：FP8 RL 训练的耦合舍入（10972）、FP8 累积与卡方检验（11081）、扩散生成分布匹配恢复（08127）显示低比特训练的后端（舍入/目标函数）成为精度瓶颈。
6. **蒸馏的机制性反思**：什么被蒸馏真正传递（10488 的 question-type invariance）、学生可达性（11322 统计流形视角）、on-policy 自蒸馏的元学习证据选择（10933）——蒸馏研究从"提点"转向"解释"。

## 五、证据与可复跑性

- 全部 91 篇的精读分析: `papers/2026-11(12)/<分类>/<arxiv_id>/tech_analysis.md`（六节结构，引用论文具体数字）。
- metadata: `metadata/2026-11/papers_index.json`（2 篇）、`metadata/2026-12/papers_index.json`（89 篇）及对应 `keywords.csv`；含 query_window / dedup_source_branches=64 / historical_analyzed_ids_count=858 / excluded_duplicate_ids=[] / new_papers_count。
- 运行环境: macOS (Apple Silicon), Python 3.9, torch 2.8.0, transformers 4.57.6；arXiv 抓取证据留存于运行方本地证据目录。
