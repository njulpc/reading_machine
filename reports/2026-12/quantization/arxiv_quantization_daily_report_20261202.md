# arXiv 模型压缩论文精读日报 — 2026-12-02

## 1. 运行信息

- **运行日**：2026-12-03（Asia/Shanghai）
- **日报主日期**：2026-12-02
- **固定检索窗口**：2026-11-30、2026-12-01、2026-12-02 三个完整自然日（00:00–23:59，本地时区，以 /abs 页 v1 提交时间归类）
- **数据源**：arXiv 官方 HTML `/new`、`/recent`、`/abs`、官方 HTML 全文或 PDF；未使用 `export.arxiv.org` 官方 API
- **扫描分类**：cs.LG、cs.CL、cs.CV、cs.AI、cs.AR；覆盖 new submissions、cross submissions 与 recent 日期分组
- **论文归属**：逐篇打开 `/abs`，以 Submission history 的 v1 时间归入对应自然日；公告批次不代替提交时间

## 2. 结论速览

- **窗口内语义复核后相关论文（去重前）**：91 篇；逐日 **36（11-30）+ 50（12-01）+ 5（12-02）**。
- **历史分支去重**：扫描 58 个远端 `origin/feature/arxiv-daily-*` 分支，以真实存在的 `tech_analysis.md` 构建 686 个历史规范化 ID；剔除 30 个历史重复 ID（11-30 为 23、12-01 为 7、12-02 为 0），metadata 仅用于交叉核验。
- **本次最终新增**：61 篇；逐日 **13（11-30）+ 43（12-01）+ 5（12-02）**，分类为 **量化 10、剪枝 6、知识蒸馏 10、其他 35**；与历史已分析集合交集为 **0**。
- **独立快照**：本分支仅从 origin/main 派生；除保留说明文件外，papers/reports/scripts/quantization/metadata 仅含本次新增成果。
- **量化复现**：10 篇均提供 `README.md + demo.py`，synthetic 数值验证 10/10 通过，共享单元测试（含 GHA 非 2 幂维度回归）全部通过；真实 Qwen3-0.6B 诊断的完成情况见第 7 节，不能把 CPU 浮点诊断解释为完整论文复现或实测加速。
- **公告边界**：运行时 `/new` 已翻为 Wednesday, 2 December 2026；Dec 2 本地日尾提交可能在后续公告批次出现，将由下一运行日的三天窗口自动回查，不把当前可见集合当作 Dec 2 的永久完整集合。

## 3. 检索与覆盖审计

| 分类 | /new new | /new cross | /new replacement | recent 目标组（完整覆盖） | 阳性对照 |
|---|---:|---:|---:|---|---|
| cs.LG | 189 | 132 | 188 | Wed, 2 Dec 2026=322；Tue, 1 Dec 2026=558；Mon, 30 Nov 2026=396 | Thu 26 Nov、Wed 25 Nov 均可见 |
| cs.CL | 67 | 74 | 98 | Wed, 2 Dec 2026=141；Tue, 1 Dec 2026=221；Mon, 30 Nov 2026=188 | Thu 26 Nov、Wed 25 Nov 均可见 |
| cs.CV | 292 | 40 | 155 | Wed, 2 Dec 2026=332；Tue, 1 Dec 2026=576；Mon, 30 Nov 2026=410 | Thu 26 Nov、Wed 25 Nov 均可见 |
| cs.AI | 151 | 204 | 226 | Wed, 2 Dec 2026=355；Tue, 1 Dec 2026=602；Mon, 30 Nov 2026=410 | Thu 26 Nov、Wed 25 Nov 均可见 |
| cs.AR | 4 | 4 | 6 | Wed, 2 Dec 2026=8；Tue, 1 Dec 2026=38；Mon, 30 Nov 2026=20 | Thu 26 Nov、Wed 25 Nov 均可见 |

三天窗口五分类去重后扫描 3,438 个唯一 ID；复用前一日 2,549 条 `/abs` 证据，本轮增量抓取 **889** 条，失败 **0**。按 v1 时间合并窗口记录 1,585 条（11-30=610、12-01=856、12-02=119）。宽关键词候选 392 条用于排序与复核，关键词不是召回门槛；362 条新候选逐条做标题与摘要语义复核。最终确认窗口相关 91 条，其中历史重复 30 条、本次新增 61 条。入口为 `https://arxiv.org/list/<category>/new` 与 `/recent`，每篇证据保留 `https://arxiv.org/abs/<id>`。

## 4. 历史去重审计

| 项目 | 数值 |
|---|---:|
| 扫描历史远端日更分支 | 58 |
| 有真实 tech_analysis.md 的历史规范化 ID | 686 |
| metadata 交叉核验 ID | 332 |
| metadata-only 但未完成分析（不计入历史） | 3 |
| 窗口相关论文（去重前） | 91 |
| 历史重复（11-30 / 12-01 / 12-02） | 23 / 7 / 0 |
| 最终新增论文（11-30 / 12-01 / 12-02） | 13 / 43 / 5 |
| 新增 ID 与历史 ID 交集 | 0 |

- 历史遍历失败数为 0；未以 `origin/main` 或昨日单分支代替全历史比较。
- 剔除的 30 个规范化 ID 及来源分支已同步写入两个月度 metadata；若 metadata 有 ID 而论文树不存在，不把它当作已分析。

### 重复 ID 与来源分支

| 重复 ID | 实际提交日期 | 来源分支 |
|---|---|---|
| 2611.40586 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40469 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40797 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41777 | 2026-12-01 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41374 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.39838 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40827 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.39925 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40952 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40616 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.39843 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.39940 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41446 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41533 | 2026-12-01 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40486 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40111 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40787 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40264 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40371 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41038 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41395 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41748 | 2026-12-01 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41600 | 2026-12-01 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41720 | 2026-12-01 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41819 | 2026-12-01 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40982 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.41874 | 2026-12-01 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40337 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40960 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |
| 2611.40453 | 2026-11-30 | origin/feature/arxiv-daily-2026-12-02 |

- 本日远端分支运行前不存在，属于新建，不把当次续跑误算为历史。

## 5. 完整论文总表与四维评分

评分为 1–10，分别对应**精度效果、压缩倍率、创新性、可复现性**。分数是基于论文证据的编辑判断，不是本机完整基准复测；压缩倍率兼顾存储、KV/token、FLOPs、延迟与吞吐。

| 日期 | arXiv ID | 分类 | 论文标题 | 精度 | 压缩 | 创新 | 复现 | 一句话结论 |
|---|---|---|---|---:|---:|---:|---:|---|
| 2026-11-30 | [2611.39870](https://arxiv.org/abs/2611.39870) | 其他压缩 | MobileLLM-R2: Advancing On-Device Language Models from Reasoning to Agents | 7 | 8 | 7 | 6 | 2.5B 模型仅用 1.2T 预训练 token 即在 AIME'24/LiveCodeBench/SWE-Bench Verified 等评测中超过所有 7.3B 以下受测模型，SWE-Bench Verified 领先 15.3 个百分点；量化后在 Apple M4 Max 上 32K 上下文仅需 3.0 GiB 推理显存。 |
| 2026-11-30 | [2611.39931](https://arxiv.org/abs/2611.39931) | 剪枝 | SparseWafer: Fast Dynamic Sparse Prefill on a Wafer-Scale Accelerator | 7 | 8 | 7 | 6 | SparseWafer 通过循环散布共享同一选择决策的 query 行消除 multicast backpressure，使稀疏 prefill 相对传统布局提速 1.31–1.49×，RULER 精度损失不超过 1.8 分。 |
| 2026-11-30 | [2611.39994](https://arxiv.org/abs/2611.39994) | 其他压缩 | Glimpse: Exploiting Draft Attention for Bandwidth-Efficient Verification in Mobile Edge Speculative Decoding | 7 | 7 | 7 | 6 | Glimpse 用 draft 模型注意力分数做 prefix 重要性代理，两-pass 验证在 6 个目标 LLM 上相对 EAGLE-3 提速 1.33–1.74×、能效 1.40–1.76×，面积开销仅 2.7%。 |
| 2026-11-30 | [2611.40030](https://arxiv.org/abs/2611.40030) | 其他压缩 | Can LLMs Recover Visual Evidence Lost to Token Compression? | 7 | 8 | 7 | 6 | 固定 token 数时，瓶颈下游编辑无法改变被压缩到不可区分的两图输出等价类，只有上游编辑才可能改变等价关系；对 Adaptive-VoCo 的复算显示其归一化优势 65% 来自 ScienceQA-Image。 |
| 2026-11-30 | [2611.40440](https://arxiv.org/abs/2611.40440) | 其他压缩 | CITE: Complementary and Irreplaceable Temporal Evidence for Keyframe Selection | 7 | 8 | 7 | 7 | CITE 把表达式分解为语义/运动因子，用冻结视觉-语言特征逐帧估计支持度，贪心选 5 帧互补证据集，不改下游模型即提升多 backbone 的 RVOS 基准。 |
| 2026-11-30 | [2611.40472](https://arxiv.org/abs/2611.40472) | 其他压缩 | EcoVid: Efficient Code to Video with a Token-Saving and Geometry-Aware Agent Harness | 7 | 8 | 7 | 6 | EcoVid 把 75% token 开销的机械簿记卸载到三个确定性运行时机制，token 用量降 84%、API 成本降 57%，布局缺陷降至 2.8%。 |
| 2026-11-30 | [2611.40596](https://arxiv.org/abs/2611.40596) | 其他压缩 | When Less Memory Helps: Selective Recall and Compression Pressure in Recurrent Models | 7 | 7 | 7 | 7 | 语言预训练的 RWKV-7 在 cued recall 中主要做 exact matching，微调可加 89 分（8%→97%，256 传记），但学到的仍是 token matching；从头训练时，有限 state 的推理时压缩压力反而推动模型学习更好的特征。 |
| 2026-11-30 | [2611.40679](https://arxiv.org/abs/2611.40679) | 其他压缩 | Bridging the Modality Gap in KV-Cache Communication via Visually Conditioned Planning | 7 | 8 | 7 | 6 | KV cache 通信在 VLM-to-LLM 场景因视觉-语言分布差距导致 cross-modal attention decay，Civil-Relay 用视觉条件下 brief planning 编码额外信息，在 4B/8B 上分别比朴素 KV projection 提升 7.21/4.82 分。 |
| 2026-11-30 | [2611.40860](https://arxiv.org/abs/2611.40860) | 其他压缩 | GistPilot: Gist-Trace-Guided Adaptive Memory Access for Personalized LLMs | 7 | 7 | 7 | 6 | GistPilot 用 User Gist Trace 把用户历史压缩为固定长度 latent KV 前缀，配合 gist 引导的访问策略选择直接回答/特定查询/粗查询/原查询检索，在 LongMemEval 与 PersonaBench 上取得最佳 Judge 分数。 |
| 2026-11-30 | [2611.40954](https://arxiv.org/abs/2611.40954) | 其他压缩 | Compare Before You Pack: Single-Pass Joint Evidence Selection for Long-Term Conversational Memory | 7 | 7 | 7 | 6 | Vernier 在冻结检索上做单趟双向集合评分与预算约束打包，零 LLM 构建即在 LongMemEval-S 超过离线构建器 ≥7.7 pp，并以 50–57% 更少 token 超过全预算 reranking 2.5–2.8 pp。 |
| 2026-11-30 | [2611.41127](https://arxiv.org/abs/2611.41127) | 其他压缩 | IndexServe: Disaggregating the Indexer as a Service for Efficient Sparse-Attention LLM Serving | 8 | 8 | 8 | 6 | IndexServe 把 indexer 的 HBM 存储与选择计算从 serving 引擎解耦，消除最后一块随上下文增长的 HBM 状态，在 Ascend A3 上 peak 输出吞吐为 vLLM/SGLang/ECHO 的 2.46–10.35×。 |
| 2026-11-30 | [2611.41420](https://arxiv.org/abs/2611.41420) | 其他压缩 | SuffiCE: Densifying Supervision for Context Compaction in Agentic Reinforcement Learning with Suffix-Compatibility Estimation | 7 | 8 | 7 | 6 | SuffiCE 用 deferred summarization 获得原上下文下的参考动作，再用 compatibility scoring 比较压缩前后动作似然作为摘要的局部奖励，在 ALFWorld/WebShop/SciWorld 上超过带压缩的 GRPO 2.6–7.3 个百分点。 |
| 2026-11-30 | [2612.00078](https://arxiv.org/abs/2612.00078) | 知识蒸馏 | AdaOPD: Multi-Turn Adaptive On-Policy Distillation of LLM Agents with Prefix Replay | 8 | 7 | 8 | 7 | AdaOPD 用 KL projection 分解出 history weight 与 token-prefix weight，自适应选择 replay 历史并按 token 缩放监督，蒸馏 Qwen3-30B-A3B-Instruct 到 Qwen3-8B，100 次更新后 macro 平均 58.7%（ReOPD 57.4%、online OPD 56.5%…… |
| 2026-12-01 | [2612.00256](https://arxiv.org/abs/2612.00256) | 其他压缩 | Graph-Aware Token Coarsening for Efficient Transformer-Based Wireless Foundation Models | 7 | 8 | 7 | 6 | WiCoM 用稀疏测量图与局部信号信息指导 token 合并，20 次 merge/block 时 encoder 计算降 47.9%、吞吐升 69.2%，16 merges 时定位误差比 PiToMe 低 10.5%。 |
| 2026-12-01 | [2612.00324](https://arxiv.org/abs/2612.00324) | 知识蒸馏 | Wav2Nano: A 157 KB Distilled Speech Model for On-Device Vocal Affect Estimation | 8 | 9 | 8 | 6 | Wav2Nano 以 157 KB、约 1/10000 参数量蒸馏 WavLM，10 秒语音 0.840 GFLOPs（WavLM 360.624），M3 CPU 单线程 19.52 ms 推理，CREMA-D 子集上 happy/angry 排序 AUC 从 0.40 提升到 0.707。 |
| 2026-12-01 | [2612.00402](https://arxiv.org/abs/2612.00402) | 剪枝 | MELT: Multimodal Efficient Layer Trimming without Labels | 8 | 8 | 8 | 6 | MELT 通过跳过层测量后续 hidden state 漂移打分、贪心逐层剪枝并用两处低秩 adapter 修复，25% 层剪枝下 27 个基准保留 84–90% 原始性能，修复仅训练 0.5% 权重、单 GPU <1 小时。 |
| 2026-12-01 | [2612.00550](https://arxiv.org/abs/2612.00550) | 其他压缩 | Native Compressed Attention: Trainable Attention with Non-Uniform KV Compression | 7 | 8 | 7 | 6 | NCA 让现有模型经 2000 步微调在 prefill 与 decode 都跑在 chunk 级压缩 KV cache 上，三个 4B 模型在 4–8× 压缩下平均成绩与未压缩模型相当，Qwen3.5-4B 4× 压缩吞吐最高提升 3.5×。 |
| 2026-12-01 | [2612.00568](https://arxiv.org/abs/2612.00568) | 量化 | Quantization Everywhere with Rotated Fourier Surrogate | 7 | 7 | 8 | 8 | RFS 用截断 Fourier 展开解析地反映量化算子结构，给出良态梯度与严格理论保证，在整数/浮点、权重/激活、QAT/QAD/PTQ 与 LLM/扩散/ViT/CNN 上全面超过强量化基线。 |
| 2026-12-01 | [2612.00664](https://arxiv.org/abs/2612.00664) | 量化 | Scaling Laws for Quantized Neural Computation: Geometry, Synthesis, and Execution | 7 | 7 | 8 | 7 | 推导分离写入在 ℓ1 下的精确 minimax 误差 Δ_a(D,M)，得到普适饱和阈值 M=2D-1；FP32 累加器进位反馈把深度斜率从 0.90 变为 0.00，给出 2^{-1.01b} 位律。 |
| 2026-12-01 | [2612.00676](https://arxiv.org/abs/2612.00676) | 知识蒸馏 | Acquire, Preserve, or Abstain: Student-Aware Factual Knowledge Distillation | 8 | 7 | 8 | 7 | ApaKD 用 teacher consistency、student stability 与 disagreement 把样本路由到获取、保留或弃权三类，在两个师生对、四个事实 QA 基准上提升保留同时保持选择性获取。 |
| 2026-12-01 | [2612.00679](https://arxiv.org/abs/2612.00679) | 知识蒸馏 | Gaze-Only Reading-Goal Classification via Knowledge Distillation From a Word-Aligned Teacher | 7 | 7 | 7 | 7 | 用 word-aligned 教师仅在训练时监督接收时序 fixation 序列的 GRU，OneStop 上平衡准确率比硬标签同款 GRU 高 3.39 个百分点，学生推理时不需文本对齐与语言编码器。 |
| 2026-12-01 | [2612.00825](https://arxiv.org/abs/2612.00825) | 其他压缩 | How Does Soft Context Compression Adapt to New Knowledge? Test-Time Refinement on Top of Supervised Training | 7 | 8 | 7 | 6 | 压缩器在新知识上丢失答案所需实体，PISCO 落后 raw-passage reader 22–28 分、xRAG 差距超 50 分；测试时 refinement 用生成器重建损失对存储向量做几步梯度，在无标签下恢复 17–57% 的差距。 |
| 2026-12-01 | [2612.00844](https://arxiv.org/abs/2612.00844) | 剪枝 | StandIn: Restoring Position and Attention Mass in Training-Free Visual Token Pruning | 8 | 8 | 8 | 7 | 剪枝使 LLaVA-1.5-7B 首层对视觉的注意力从 62% 跌到 26%，StandIn 让保留 token 保持原位置并通过 log-mass logit bias 继承被替代 token 的注意力质量，64 token 下保留 98.1% 全模型性能（基线 96.4%），1.94× 加速。 |
| 2026-12-01 | [2612.00909](https://arxiv.org/abs/2612.00909) | 其他压缩 | Evaluating KV-Cache Eviction Policies for LLM Agents: The Effect on the Shared System Prompt | 7 | 8 | 7 | 6 | 当 session 只保留 1/8 cache 时，四个按注意力或位置选 token 的逐出策略最多只保留 14% 共享前缀，模型几乎无法回忆工具用法；prefix caching 下保留整个前缀不花额外内存，且使工具文档回忆接近全恢复、命令格式合规率提升 10–22 个百分点。 |
| 2026-12-01 | [2612.00941](https://arxiv.org/abs/2612.00941) | 知识蒸馏 | From Enterprise Pipelines to Agent Context: Distilling Compact Models for Schema Lineage | 8 | 7 | 8 | 7 | 用 SLiCE 评分≥0.95 的 GPT-4.1 推理轨迹做 SFT、再以 Graded SLiCE 分级奖励做 GRPO 的两阶段蒸馏，使 7B 模型达到 GPT-4o 级 pipeline-macro SLiCE（0.5843 vs 0.5764），并把其 lineage 注入 text-to-SQL agent 后将 lineage 依赖问题的执行准确率…… |
| 2026-12-01 | [2612.00946](https://arxiv.org/abs/2612.00946) | 其他压缩 | Singular Value Decomposition for Visual Geometry Model Compression | 7 | 8 | 8 | 7 | 分析发现 Linear 层占 VGGT 参数 91.65%、π3 参数 99.74%，主导推理 FLOPs；固定压缩率次优因为奇异分量重要性随输入变化——SVD3 用熵引导秩分配+输入自适应保留率映射，在 VGGT 与 π3 上推理成本降低 30%+ 且性能退化显著小于固定比率基线 |
| 2026-12-01 | [2612.01009](https://arxiv.org/abs/2612.01009) | 其他压缩 | Direct, Proxy, or Joint? Tracing Compression-Induced Fairness Drift in LLMs with Harsanyi Interactions | 7 | 6 | 9 | 7 | FairDrift 用四个 prompt/记录把公平性变化分解为敏感属性单独、任务属性代理（proxy）、两者联合三条路线；3 个 LLM 家族的 69 个精度合格模型-数据集对中 55% 呈现 proxy 漂移大于敏感漂移；group parity 几乎不动的模型仍翻转多达 9.7% 的全测试决策 |
| 2026-12-01 | [2612.01081](https://arxiv.org/abs/2612.01081) | 知识蒸馏 | Student Decisions Also Matter in On-Policy Distillation | 8 | 7 | 8 | 7 | SSA 识别学生已能产出正确答案的轨迹，定位教师分配概率低于学生的 token（即师生分歧位置），在这些位置施加与分歧成正比的“阻力”，降低冲突处的教师学习压力——相比基线减少既有能力损失，同时学到更多新知识并取得更好 benchmark 表现 |
| 2026-12-01 | [2612.01083](https://arxiv.org/abs/2612.01083) | 知识蒸馏 | Feature-Based Knowledge Distillation for Lightweight Vibration Sensing and Bearing Anomaly Detection | 8 | 8 | 7 | 8 | 卷积教师引导的学生在 PRONOSTIA Fold A 达 79.34% 准确率、F1 55.06%（无 FKD 为 77.87%/50.63%），Fold B 达 95.76%/93.59%（无 FKD 为 90.03%/82.15%）；学生仅 2,841 参数、约 0.265 MFLOPs/输入窗口 |
| 2026-12-01 | [2612.01105](https://arxiv.org/abs/2612.01105) | 其他压缩 | CAR-KV: Conditional Visual KV Incremental Delivery for Disaggregated Edge VLM Serving | 8 | 9 | 8 | 6 | 现有视觉 KV 驱逐按静态重要性评分排序，忽视保留条目间的语义冗余；CAR 按边际注意力重建增益迭代选择 KV 条目（随保留集增大动态调整候选优先级），TCR 跨轮复用解码节点已缓存的有效 KV、只传缺失的任务相关条目——Qwen2.5-VL-7B/LLaVA-NeXT-7B 四 VQA 基准上比 TGV-KV 最多 +3.26 分，TCR 累计逻辑 KV 传输…… |
| 2026-12-01 | [2612.01154](https://arxiv.org/abs/2612.01154) | 其他压缩 | Adaptive Token Selection via Dynamic Routing Tree for Video Large Language Models | 9 | 9 | 8 | 7 | 现有 token 压缩受预定全局预算约束，无法适应视频内容多样性导致冗余或信息丢失；AdaInfoSelector 用自顶向下信息密度 DRT 将 token 按优先级分层，IAS 在规定信息损失容忍度内跨层动态构建紧凑代表子集，未选 token 按特征相似度合并——Qwen2.5-VL 压缩 92.2% token 仍保留 96.1% 原始性能，Qwen3-V…… |
| 2026-12-01 | [2612.01165](https://arxiv.org/abs/2612.01165) | 其他压缩 | Approaching the Bit Limit: Lossless Latent Compression with Rate-Verifiable Environments | 8 | 9 | 9 | 6 | 自然图像熵未知导致学习压缩只能靠经验对比；作者构造语义熵精确可算的受控环境作 testbed，提出渐进无损潜压缩（PLLC）——先学习满足参考性能的量化瓶颈，再渐进加强率正则——在受控分类/分割环境中以接近已知语义熵下界的编码率保持参考性能，并在 Caltech-101/Cityscapes 真实数据上压缩潜表示同时保持下游任务性能 |
| 2026-12-01 | [2612.01177](https://arxiv.org/abs/2612.01177) | 量化 | QWER: Quantized Weights and Errors in Reasoning at Three Bits | 6 | 6 | 8 | 8 | AIME 2025（30 题×4 采样）精度从 77.5% 掉到 55.0%（-22.5 点，95% bootstrap 区间 10.8-35.0），平均输出长度仅 +3.1%（区间含 0），每正确答案 token 成本 +45%（几乎全部因为解题数变少）；仅用 KL 加权的单次 retry（指标与门槛预先固定）在未见问题轨迹上把对 GPTQ 的 holdout…… |
| 2026-12-01 | [2612.01178](https://arxiv.org/abs/2612.01178) | 剪枝 | Beyond Accuracy: Evaluating Evidence Preservation under Visual Token Pruning in MLLMs | 8 | 6 | 8 | 7 | 用 token 数匹配的“恢复被剪证据 token vs 恢复非证据 token”对照实验检验证据丢失对剪枝致错的贡献：跨多种剪枝方法、token 预算与 MLLM，恢复证据带来的恢复远大于恢复同数量非证据，而相近任务准确率可掩盖截然不同的证据保持行为——证据保持应成为剪枝评估的补充指标 |
| 2026-12-01 | [2612.01194](https://arxiv.org/abs/2612.01194) | 其他压缩 | LiSC: Lesion-Size-Stratified Compression Analysis Shows Small Lesions Vanish While Dice Stays Flat in White Matter Hyperintensity Segmentation | 8 | 8 | 8 | 7 | 1.98M→0.12M 参数（16 倍）时 DSC 仅降 0.016，但小病灶召回降 0.197——约 12 倍大的损失被 Dice 掩盖；四种压缩族+注意力变体在匹配参数预算下对比：去除 U-Net 最深层给出最高小病灶召回 0.479（与 4 倍大模型无显著差异、DSC 接近基线），但代价是 3.4 倍 MACs；匹配算力下召回增益被更低病灶精度抵消——WM…… |
| 2026-12-01 | [2612.01198](https://arxiv.org/abs/2612.01198) | 量化 | NeuroBlu Medication Insights Model: Expert-Reviewed LLM Pre-Annotation and Quantization for Efficient Medication Extraction from Clinical Notes | 8 | 8 | 7 | 8 | Hybrid（LLM 预标注+专家审核）等量下匹配人工标注（drug F1 0.875 vs 0.869，95% CI -2.4~+3.9）且在 changed drug status（+18.2）与 change reasons（+22.3）更优；FP8/NVFP4 把模型从 50.31GB 压到 27.03GB/16.62GB、吞吐提升 1.5×/2.1×；…… |
| 2026-12-01 | [2612.01233](https://arxiv.org/abs/2612.01233) | 其他压缩 | AttnEx: Sparse-Attention Indexing with Per-Layer Head Allocation and Streaming Top-k | 8 | 8 | 8 | 5 | DeepSeek-V3.2 中 indexer 占 128K token 注意力时间的 74%（FP8 打分 9.0ms + 两遍 top-k 1.9ms vs 稀疏注意力 3.9ms）；AttnEx 按各层注意力覆盖率（所选 key 覆盖的注意力概率质量份额）确定 indexer head 数——每层约 15 head（DeepSeek-V3.2 64、GLM…… |
| 2026-12-01 | [2612.01288](https://arxiv.org/abs/2612.01288) | 其他压缩 | CARVE: Efficient Cache-Fused RAG with Task-Aware Recomputation and KV-Scaling | 8 | 9 | 8 | 5 | token 级选择性重计算会漏任务相关的跨 chunk 交互、碎片化语义且重用内容干扰生成；CARVE 用实体-链接规划器（离线实体-chunk 图+在线查询条件 planner）在 chunk 对粒度识别并重计算任务相关修复对，位置感知 KV 缩放降低重用 VALUE 向量对生成的干扰——3 数据集 5 模型上 F1 比 CacheBlend 平均 +4.1（…… |
| 2026-12-01 | [2612.01314](https://arxiv.org/abs/2612.01314) | 量化 | TriSpark: A Sparse Ternary Spiking Transformer with Event-Driven Acceleration on Edge FPGAs | 8 | 8 | 8 | 6 | 三值脉冲在 Q/K/V 分支保留正负响应（克服二值脉冲表达力瓶颈），块级可学习缩放调整注意力输出幅度；RIA 引导 8:16 半结构化剪枝在 Q/K/V 与 MLP 投影层达 50% 稀疏；PYNQ-Z2 FPGA 上面积归一化能效 10.32 GOPS/W/kLUTs（ExSpike 1.46×、FireFly-T 2.8×），RIA 8:16 剪枝使单图能量…… |
| 2026-12-01 | [2612.01353](https://arxiv.org/abs/2612.01353) | 其他压缩 | NOVATE: Closed-Loop Rate--Distortion Optimization for Training-Free Video Token Compression | 9 | 9 | 8 | 7 | 闭环帧级预算分配（CFBA）从时间变化初始化预算、再用保留历史反馈精炼；失真引导 token 选择（DTS）选遗漏成本最高的 token；仅 10% 视觉 token 时保留 LLaVA-OneVision-7B 98.1%、LLaVA-Video-7B 95.8% 原始性能，为对比方法中最高——15% 及以下保留率时平均值最高 |
| 2026-12-01 | [2612.01389](https://arxiv.org/abs/2612.01389) | 量化 | Less Random, More Incoherent: Greedy Hadamard Alignment for LLM Quantization | 7 | 6 | 8 | 8 | RHT 的随机符号翻转不利用目标数据分布信息；GHA 用池化代表激活（channel-wise median）、平坦目标上的贪心搜索、固定目标后解析最优的对齐步骤构建 signed-permutation 预处理器——对方向对齐且跨校准源稳定的激活最有效；KV cache 量化增益最强、hidden states 中等、推理开销几乎为零 |
| 2026-12-01 | [2612.01483](https://arxiv.org/abs/2612.01483) | 知识蒸馏 | RISE-DMD: Reward-Improved Self-Evolving Distribution Matching Distillation for Black-Box Reward Optimization | 8 | 8 | 9 | 6 | 黑盒奖励只给最终样本的标量评价，不直接给出 DMD 所需的目标分布或边际速度场；RISE-DMD 的 Reward Score 在当前学生的 on-policy 样本与奖励反馈上训练，DMD 用学到的场更新少步学生，学生再生成下一轮训练数据使目标分布随学生共同演化——SD3.5 Medium 上 6 项偏好与质量指标中 5 项均值最高（含全部 3 项未用于训练的…… |
| 2026-12-01 | [2612.01664](https://arxiv.org/abs/2612.01664) | 量化 | BitState: Language Modeling with Binary Parameters and Discrete States | 7 | 9 | 9 | 6 | 把信息 bit 直接当作有限离散状态上的学习离散特征：二进制 token 码本+二进制转移矩阵+有限离散记忆，线性时间处理序列；STE 端到端训练；匹配 128-Mbit 存储预算下验证 NLL 比 BitNet b1.58 低 0.14-0.24 nats、比全精度 Transformer 低 0.18-0.30 nats，估计算术能量分别省 2.7×/9.3…… |
| 2026-12-01 | [2612.01698](https://arxiv.org/abs/2612.01698) | 知识蒸馏 | CP-MOPD: Consensus Policy-Guided Multimodal Multi-Expert On-Policy Distillation | 8 | 7 | 8 | 7 | 每个 token 位置选专长与教学方向对齐最强的专家，并按跨专家教学一致性与正专长对齐过滤监督——不同专家在同一学生轨迹内监督交错 token，实现细粒度跨领域知识迁移；Qwen3-VL-4B 上三类任务平均相对提升 18.4%/12.4%/8.3%，8B 上三类均值全升；约 60%-65% token 级监督被掩码仍提升——监督质量重于数量 |
| 2026-12-01 | [2612.01720](https://arxiv.org/abs/2612.01720) | 其他压缩 | PéPITE: Position-Preserving Image Token Exclusion for Efficient GUI Grounding | 8 | 8 | 8 | 7 | 按视觉编码器嵌入的 mean pairwise cosine 相似度评冗余、丢弃最冗余分数 ρ；保留 token 保持原 2D 位置（不合并不重编号，保住定位所需空间身份），评分只依赖图像本身——ρ=0.5 时 7 个开源 grounding 模型中 5 个在 ScreenSpot-v2 中位数仅 -1.2 分、ScreenSpot-Pro -3.0；模拟 ag…… |
| 2026-12-01 | [2612.01722](https://arxiv.org/abs/2612.01722) | 剪枝 | Laying Off Experts: Domain-Conditioned Pruning of Mixture-of-Experts Models | 8 | 8 | 8 | 7 | 用 activation rate 与 REAP 两种 saliency 评分，重采样噪声下限检验逐层路由分歧：生物医学与法律路由在每一层都与通用文本及彼此显著发散；均匀分配下去除某领域自有排序 25% 专家，领域内 PPL 仅升 7%-15%（随机剪枝约 +52%）；但准确率在 25% 去除时低 7-13 分——PPL 小升不保证任务精度；物理剪枝内存近似按专…… |
| 2026-12-01 | [2612.01766](https://arxiv.org/abs/2612.01766) | 其他压缩 | Measured Once: How Far Do Visual-Token Reduction Speedups Travel Across Hardware? | 8 | 7 | 9 | 7 | 7 个已发表方法官方代码在 6 硬件平台（A100/RTX 3090/4060 Ti/3060/Jetson Orin Nano 8GB/QCS6490 NPU）统一环境统一 harness 重测：同一未剪枝模型在租来 A100 上不同容器端到端延迟差 2.7×；可设 token 预算的 15 个案例中 14 个精度损失复现（2.0 F1 内），而需适配的 6 …… |
| 2026-12-01 | [2612.01782](https://arxiv.org/abs/2612.01782) | 其他压缩 | AlignKV: Exact Evidence Recovery via Future-Use Distillation and Block-Aligned KV Selection | 8 | 9 | 9 | 6 | token 级保留决策打断关键证据连续性，低冗余 span（UUID/Base64）被切碎——Flag-in-Haystack 诊断基准实测：AlignKV 把 FullKV 未来注意力蒸馏到 75,778 参数块对齐评分器+固定预算结构化选择，Llama-3.1-8B @B=512 精确 span 恢复 90.6%（116/128，FullKV 95.3%，匹…… |
| 2026-12-01 | [2612.01812](https://arxiv.org/abs/2612.01812) | 其他压缩 | SERA: Coupling Representative Selection and Budget Allocation for Video Token Compression | 8 | 9 | 8 | 7 | 现有方法用分离标准选代表与分配预算，未显式考虑所选 token 保持场景上下文与时间变化的程度；SERA 对每个候选区域选使“归一化状态误差与变化加权事件误差中较大者”最小化的代表 token，区域成本指导空间划分与帧级分配——Qwen3-VL-8B 上 7 个保留率（5%-30%）全部 SOTA，32 帧 5% token 保留时保 90.5% 未压缩准确率均值 |
| 2026-12-01 | [2612.01823](https://arxiv.org/abs/2612.01823) | 其他压缩 | Dual-Band Attention: Efficient LLM Inference With Lightweight Block Sparsity Estimation | 8 | 9 | 8 | 6 | 双频带采样与 tensor folding 的轻量估计器高效识别高重要性注意力块；紧凑块掩码减少存储并引导硬件对齐块稀疏 kernel 跳过未选块的计算与内存访问；Llama-3.1-8B @128K 全模型 prefill 比 FlashAttention 2 快 2.07×（A100）/比 FlashAttention 3 快 1.82×（H20），RULE…… |
| 2026-12-01 | [2612.01875](https://arxiv.org/abs/2612.01875) | 知识蒸馏 | Time-Reversal On-Policy Distillation for Video LLMs | 8 | 7 | 8 | 7 | Video-LLM 中间隐藏表示编码时间方向信息（Qwen2.5-VL-7B 线性探针 72% 准确率）但原生输出仅 55%（接近随机 50%）；TRoD 用视频与其精确时间反转作反事实对，训练学生选择性放大冻结教师预测中的方向敏感分量、保留方向不变共享信息——无需方向标签、外部奖励或架构改动，8 项时间基准平均分提升 |
| 2026-12-01 | [2612.01902](https://arxiv.org/abs/2612.01902) | 其他压缩 | PickPack: Scaling Context Extension To Millions Of Tokens With Sparse Attention | 8 | 8 | 8 | 7 | Pack 把每个 query-key 对映射到训练窗口内的相对位置（解决 OOD 位置嵌入）；Pick 用 pre-softmax logits 动态决定跳过哪些 key 块（解决二次复杂度）；50% 稀疏下 8 个 Qwen3 尺寸/长度配置中 7 个比纯 Pack 更准且快至 1.2×；对比 Qwen2.5/3.5/3.8 出厂配方，128K-1M 高 1.…… |
| 2026-12-01 | [2612.01990](https://arxiv.org/abs/2612.01990) | 剪枝 | RIVET: Router-Informed, Verifier-Guided Expert Tailoring for MoE Self-Speculative Decoding | 8 | 8 | 8 | 6 | 现有自推测解码主要针对稠密模型跳整层/模块，未利用 MoE 专家级稀疏，且 batch 增大时加速衰减；RIVET 三级决策构建训练-free 稀疏草稿路径，全目标模型按标准推测接受规则验证、保持输出分布——最高 1.55× 端到端加速（vs vanilla MoE 自回归），batch 增大时保留更大分数的 batch-1 加速 |
| 2026-12-01 | [2612.01998](https://arxiv.org/abs/2612.01998) | 其他压缩 | GOCS: Gradient Backpropagation of One Chunk is All You Need for Streaming Video Generation | 8 | 9 | 8 | 6 | 常规多 chunk backward 为每个监督 chunk 保留独立计算图，峰值内存随 rollout 长度增长；GOCS 先 no-grad rollout 构建单一全窗口分布匹配目标，再按时间序 replay 轨迹并对每个监督 chunk 立即反传——在 stop-gradient chunk 间转移、精确 cache replay、梯度累积期间参数固定下…… |
| 2026-12-01 | [2612.02036](https://arxiv.org/abs/2612.02036) | 量化 | SealKV: Accurate Low-Bit KV Compression for Faster LLM Inference | 9 | 9 | 9 | 6 | 密封块（token 到齐后才编码）把 trellis 编码与最新 token 解耦，暴露邻近 token 共享、旋转无法去除的每通道偏移——减去后使三种现有量化器在 GPT-OSS-120B 检索最多 +32 分；无校准 3bit+ 实际无损、2bit SOTA：KV 内存缩 6.6× 而 Qwen3-14B 仅失 0.37 分；vLLM 端到端集成 64K 上…… |
| 2026-12-01 | [2612.02106](https://arxiv.org/abs/2612.02106) | 量化 | SCORE: Turning Quantization Perturbations into Multimodal Alignment Gains through Dynamic Routing | 9 | 7 | 9 | 6 | 现有量化忽视逐块误差累积扭曲语义流轨迹；不同块输出语义流对量化精度敏感度差异大且依赖输入，静态策略无法利用；SCORE 按查询动态选择不同位宽的逐块计算路径，位宽条件流匹配校正每块量化表示，精度约束下对齐风险优化——2-7 bit 预算下持续保持跨模态语义对齐，24 个模型-预算操作点全部最高 mR；4bit CLIP B/16 达 68.73 mR（直接量化 …… |
| 2026-12-02 | [2612.02170](https://arxiv.org/abs/2612.02170) | 其他压缩 | Robust Binary-Compressed Communication in Distributed Learning and the Optimality of SignSGD | 7 | 9 | 9 | 7 | 证明符号向量多数投票：(i) 对控制 f<n/2 个 worker 的全知串通对手是鲁棒聚合规则（无输入假设）；(ii) 输入输出均为二进制向量时最优；(iii) SignSGD+多数投票 Byzantine 容错；确定性多数投票 κ*(MV)=(n-1)/(n-2f+1)（奇 n）、n/(n-2f)（偶 n），在 f=(n-1)/2（奇 n）时匹配通用下界 f…… |
| 2026-12-02 | [2612.02199](https://arxiv.org/abs/2612.02199) | 量化 | STORK: STeps Or Reduced-precision Kernels? | 8 | 8 | 9 | 6 | 证明扩散采样器精确 strided ELBO 跨步可分，推导 denoiser 扰动的精确变化，leading order 下复用 FP schedule 把 schedule 依赖部分乘以 1+CV²(√r̃)（二阶效应，对 masked diffusion LM 同样成立）；预注册实验（LLaDA-8B/PixArt-α/SDXL）显示自有 schedule…… |
| 2026-12-02 | [2612.02283](https://arxiv.org/abs/2612.02283) | 其他压缩 | Anchor: Amortized KV-Cache Compaction for Procedural Skills | 8 | 8 | 8 | 6 | 识别 anchoring effect：知识保持（重建）与指令跟随（工具调用）顺序训练时第二阶段抹去第一阶段存储的大部分知识；ANCHOR 用低权重重建目标锚定的 on-policy 蒸馏训练 emitter 网络（单次前向对未见技能产出压缩 KV 前缀）；4× 压缩下在两个 LLM 骨干恢复 65.1%/58.9% 全上下文工具使用保真度（四个基线 5.5%-…… |
| 2026-12-02 | [2612.02307](https://arxiv.org/abs/2612.02307) | 其他压缩 | Compressing Gated DeltaNet States with a Shared Value Basis and an Adaptive Residual | 9 | 9 | 8 | 7 | 固定模型权重下校准跨层跨请求共享的 value 基，配对生成期自适应低秩残差；Qwen3.5-2B batch 8 共享比完全自适应分解省 11.4% 常驻循环存储；INT8 打包系数达 9.17× 压缩（含基与 scale）；4K prompt 预算下 Spectral/Plane 在 RULER 低 0.09/0.26 分、LongBench 0.11 分内…… |
| 2026-12-02 | [2612.02368](https://arxiv.org/abs/2612.02368) | 其他压缩 | Shorter Sequences, Faster Models: Sequence Length Compression as a Stackable Primitive for LLM Training and Inference | 8 | 9 | 9 | 7 | 所有让注意力更便宜的方法（KV 削减、受限感受野、替换注意力算子）都保持 token 数不变；单一归一化-投影模块（X·h²+2h 参数，<3%）足以预训练原生在压缩序列上运行的 LLM（含自身生成 token）；恰好一次覆盖每个自回归解码状态的训练构造消除训练-推理失配；79M-537M 受控 scaling：537M @2× 压缩近 parity；prefi…… |

## 6. 整体分析

### 量化（10 篇）

本批量化主线由“单纯降位宽”转向**误差来源定位、校准分布和部署系统协同**。SealKV 发现密封块之间共享的 per-channel 偏移是旋转无法消除的量化障碍，并在 vLLM 中报告 2bit 下 6.6× KV 内存缩减、Qwen3-14B 仅失 0.37 分；QWER 将推理模型 3bit 的代价拆为精度崩塌与输出长度变化，报告 AIME 2025 从 77.5% 至 55.0%、长度仅 +3.1%，同时如实给出首版加权失败与 KL 仅部分改善的阴性结果。GHA 用校准激活替代随机 Hadamard 符号，SCORE 通过动态位宽路由与逐块校正处理量化漂移，说明量化误差开始被当作可利用的输入依赖结构。

部署侧同样有两类重要提醒：NeuroBlu 在 27B 医疗抽取模型上证明 FP8 在 7/8 字段满足 3 点 F1 非劣边际，而 NVFP4 只有 4/8，不能把位宽收益直接当成字段级无损；STORK 的预注册实验则显示，自有 schedule、ELBO 最优 schedule 和联合步数-精度动态规划均不优于固定 schedule，真正显著的等成本收益来自更多 8bit 步数，且明确区分 roofline 与 wall-clock。BitState 探索所有参数严格 1bit 的离散语言模型，TriSpark 将三值脉冲与 8:16 稀疏落到 FPGA；这些为极端压缩提供架构侧证据，但任务与规模仍有限。

### 剪枝（6 篇）

剪枝研究呈现“**领域结构 + 证据保持 + 实测效率**”三条线。Laying Off Experts 在 OLMoE 上逐层验证领域路由分歧，25% 领域专家剪枝仅使 PPL 上升 7%–15%，但准确率下降 7–13 分，明确否定“PPL 近似无损即任务无损”。Beyond Accuracy 通过同数量恢复证据/非证据的对照，指出相近准确率会掩盖不同的证据保持。MELT、StandIn、RIVET 与 SparseWafer 分别探索混合专家、扩散、专家草稿和硬件级稀疏，显示剪枝评价正从静态参数率走向路由、任务结构和端到端 wall-clock。

### 知识蒸馏（10 篇）

本批最集中的新问题是**选择性监督**。Student Decisions Also Matter 揭示 on-policy 蒸馏会破坏学生本来正确的行为，并以 token 级师生分歧做自锚定；CP-MOPD 在多教师下屏蔽 60%–65% token 监督仍取得提升，支持“监督质量重于数量”。AdaOPD、CP-MOPD、Time-Reversal OPD 与 RISE-DMD 将 OPD 扩展到开放数据、多专家、视频方向性和黑盒奖励；Wav2Nano、ApaKD、Feature KD、Schema Lineage 等则证明小模型蒸馏在语音、边缘感知、振动监测和企业代码上的可部署性。共同趋势是从全轨迹模仿转向学生状态感知、教师共识与目标分布自演化。

### 其他压缩方向（35 篇）

视频/视觉 token 压缩仍是高产方向：AdaInfoSelector 在 Qwen2.5-VL 上以 92.2% token 削减保留 96.1% 性能，NOVATE 用 10% token 保留 98.1%/95.8%，SERA 在 5% 保留率下保持 90.5%。KV 侧 AlignKV 将 token 保留的碎片化定位为 UUID/Base64 精确回忆失败主因，CAR-KV、Anchor 与循环状态压缩扩展了跨轮复用、技能摊销和 DeltaNet 状态。长上下文中 PickPack、DBA、AttnEx、CARVE 分别处理位置外推、块稀疏、indexer 容量与 RAG cache 修复。

最值得注意的方法论信号是 Measured Once：同一未剪枝模型在不同 A100 容器中端到端延迟可差 2.7×，无 token 预算接口的方法 0/6 复现原引用精度损失，发表数值在论文间被照抄且比实测大 12–32 点。结合 FairDrift、LiSC 和 PLLC，本批反复强调：**聚合精度与单一效率数字不足以验收压缩，结构化诊断、任务分层与目标硬件实测不可省略**。

## 7. 量化复现汇总

| arXiv ID | 复现机制 | synthetic 实测 | 真实 Qwen3-0.6B 范围 |
|---|---|---|---|
| 2612.00568 | Quantization Everywhere with Rotated Fourier Surrogate | 对称 RTN 0.09537 → LSQ-STE 0.08946 / RFS 0.08917，RFS 略优 0.3% | CPU FP32 诊断完成；logits 相对误差 0.4283，4 token 贪心生成与有限值检查通过 |
| 2612.00664 | Scaling Laws for Quantized Neural Computation: Geometry, Synthesis, and Execution | 资源-only scaling 拟合 RMSE 0.41008 → 测量剖面 0.25761（-37.2%） | CPU FP32 诊断完成；logits 相对误差 0.4940，4 token 贪心生成与有限值检查通过 |
| 2612.01177 | QWER: Quantized Weights and Errors in Reasoning at Three Bits | 朴素 KL 加权 0.451279、集中加权 0.277420 均差于均匀 0.245854，如实复现失败模式 | CPU FP32 诊断完成；logits 相对误差 0.5251，4 token 贪心生成与有限值检查通过 |
| 2612.01198 | NeuroBlu Medication Insights Model: Expert-Reviewed LLM Pre-Annotation and Quantization for Efficient Medication Extraction from Clinical Notes | 权重误差 FP8=0.008965、NVFP4=0.092135（约 10×），对应字段级风险 | CPU FP32 诊断完成；logits 相对误差 0.4787，4 token 贪心生成与有限值检查通过 |
| 2612.01314 | TriSpark: A Sparse Ternary Spiking Transformer with Event-Driven Acceleration on Edge FPGAs | 三值启发式 scale 误差 1.80820 → 可学习块 scale 0.79781；8:16 稀疏恰 50% | CPU FP32 诊断完成；logits 相对误差 1.8398，4 token 贪心生成与有限值检查通过 |
| 2612.01389 | Less Random, More Incoherent: Greedy Hadamard Alignment for LLM Quantization | 锚点平坦度 2.43 → 1.92；GHA 与 RHT 量化误差相当，未夸大迁移收益 | CPU FP32 诊断完成；logits 相对误差 0.6508，4 token 贪心生成与有限值检查通过 |
| 2612.01664 | BitState: Language Modeling with Binary Parameters and Discrete States | 1bit sign logits 误差 0.7178、1.58bit 0.5969、INT4 0.0835，量化代价可见 | CPU FP32 诊断完成；logits 相对误差 1.9139，4 token 贪心生成与有限值检查通过 |
| 2612.02036 | SealKV: Accurate Low-Bit KV Compression for Faster LLM Inference | 2bit KV 代理误差由 raw 0.43990 降至偏移+RHT 0.04772（-89.2%） | CPU FP32 诊断完成；logits 相对误差 0.6664，4 token 贪心生成与有限值检查通过 |
| 2612.02106 | SCORE: Turning Quantization Perturbations into Multimodal Alignment Gains through Dynamic Routing | 静态分配 0.48270 不优于均匀 0.23319；mean-drift 一阶校正仅小幅改善，保留完整 flow-matching 边界 | CPU FP32 诊断完成；logits 相对误差 1.4924，4 token 贪心生成与有限值检查通过 |
| 2612.02199 | STORK: STeps Or Reduced-precision Kernels? | 等成本 KL：6 步 FP16=0.15049、12 步 8bit=0.02166、12 步 MXFP4=0.22648，复现论文排序 | CPU FP32 诊断完成；logits 相对误差 0.8154，4 token 贪心生成与有限值检查通过 |

复现代码统一位于 `scripts/quantization/<arxiv_id>/`，共享工具为 `scripts/quantization/qwen3_common.py`，批量测试为 `scripts/quantization/test_quantization_reproductions.py`。真实模型采用本机缓存的 Qwen3-0.6B、CPU FP32、两条短提示与每层最多 32 token；导出的为 dequantized 浮点 NPZ 而非 packed checkpoint，不能据此声称真实内存倍率、任务精度或部署加速。

## 8. 证据边界与未完成项

- 59 篇读取官方 HTML 全文；2612.01198、2612.01722 无官方 HTML，使用官方 PDF 文本，已在逐篇分析中标注。
- 分析基于摘要与可获取全文；本批不重新训练论文原模型，不在 Qwen3-0.6B 上复刻医疗、AIME、扩散生成或 FPGA 基准。
- QWER/GHA/SCORE 的玩具代理存在阴性或有限改善，已在 demo 与 README 如实保留，未把失败结果包装成论文结论。
- 12 月 2 日日尾论文可能落在下一公告批次；明日三天窗口继续覆盖，不以当前网页可见性推断永久零结果。
- 评分用于横向组织阅读优先级，不替代任务级精度复测或目标硬件部署验收。
