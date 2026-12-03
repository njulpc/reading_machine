# arXiv 量化与模型压缩领域论文日报

**运行日期**: 2026-12-04（Asia/Shanghai）  
**检索窗口**: 2026-12-01 ~ 2026-12-03（R-3 ~ R-1 三个完整自然日，主日期 2026-12-03）  
**数据来源**: arXiv 官方 HTML 网页（cs.LG / cs.CL / cs.CV / cs.AI / cs.AR 的 /new 与 /recent，new submissions 与 cross-lists 全量扫描，未使用 arXiv API）  
**历史去重基准**: 全部远端 origin/feature/arxiv-daily-* 分支（只读）

---

## 〇、去重审计

| 审计项 | 数值 |
|---|---|
| 扫描历史日更分支数 | 59 |
| 历史已分析论文数（规范 ID，含 tech_analysis.md 实证） | 747 |
| 窗口逐日原始相关数 | 2026-12-01: 40（37 历史重复 + 3 新增）；2026-12-02: 33（5 历史重复 + 28 新增）；2026-12-03: 4（0 重复 + 4 新增） |
| 窗口原始相关总数 | 77 |
| 排除历史重复数 | 42 |
| **本次新增分析数** | **35**（quantization 9 / pruning 10 / knowledge_distillation 3 / other 13） |

去重方法：三天窗口内先跨日期/分类/关键词按规范化 ID（去 v1/v2 后缀）去重，再对每个历史远端分支 执行 git ls-tree 提取 papers/*/tech_analysis.md 的规范 ID 构建历史已分析集合（metadata 仅作交叉核验，无 tech_analysis.md 实证者不计入）；最终新增集合与历史已分析集合交集为空（提交前已重验）。

**重复 ID 来源分支**：42 个历史重复 ID 全部可在历史分支树中找到对应 tech_analysis.md；来源分布示例：2611.41748（origin/feature/arxiv-daily-2026-12-02）；2611.41777（origin/feature/arxiv-daily-2026-12-02）；2611.41874（origin/feature/arxiv-daily-2026-12-02）；2612.00256（origin/feature/arxiv-daily-2026-12-03）；2612.00324（origin/feature/arxiv-daily-2026-12-03）；2612.00550（origin/feature/arxiv-daily-2026-12-03）；2612.00568（origin/feature/arxiv-daily-2026-12-03）；2612.00664（origin/feature/arxiv-daily-2026-12-03）；2612.00825（origin/feature/arxiv-daily-2026-12-03）；2612.00844（origin/feature/arxiv-daily-2026-12-03）；2612.00909（origin/feature/arxiv-daily-2026-12-03）；2612.00941（origin/feature/arxiv-daily-2026-12-03）；2612.00946（origin/feature/arxiv-daily-2026-12-03）；2612.01009（origin/feature/arxiv-daily-2026-12-03）；2612.01083（origin/feature/arxiv-daily-2026-12-03）；2612.01105（origin/feature/arxiv-daily-2026-12-03）；2612.01154（origin/feature/arxiv-daily-2026-12-03）；2612.01177（origin/feature/arxiv-daily-2026-12-03）；2612.01178（origin/feature/arxiv-daily-2026-12-03）；2612.01194（origin/feature/arxiv-daily-2026-12-03）；2612.01198（origin/feature/arxiv-daily-2026-12-03）；2612.01233（origin/feature/arxiv-daily-2026-12-03）；2612.01288（origin/feature/arxiv-daily-2026-12-03）；2612.01314（origin/feature/arxiv-daily-2026-12-03）； 等，完整映射见 metadata。

---
## 一、论文总览表（35 篇新增）

| 序号 | arXiv ID | 论文标题 | 第一作者 | 提交日期 | 领域 |
|:---:|---|---|---|:---:|---|
| 1 | 2612.01267 | How Do RNNs and Transformers Divide Labor in Hybrid Language Models? | Cheng, Ke 等 | 12-01 | other |
| 2 | 2612.01468 | Pruning Redundant Literals in Tsetlin Machines via Minimal Co-Firing Clauses | Dumbre, Kunal 等 | 12-01 | pruning |
| 3 | 2612.01891 | TranscribePsy-250M: Pareto-Optimal Multilingual Speech Recognition for On-Device Use | Liu, Tianchi 等 | 12-01 | quantization |
| 4 | 2612.02359 | Ocula: Active Sparse Perception Makes Better Visual Encoders | Wu, Bixing 等 | 12-02 | other |
| 5 | 2612.02686 | QUOTE: Query-Anchored Unbalanced Optimal Transport for Efficient Video Temporal Grounding | Yu, An 等 | 12-02 | other |
| 6 | 2612.02732 | HAViST: Heterogeneous Audio-Visual Spatial-Temporal Distillation | Li, Yifan 等 | 12-02 | knowledge_distillation |
| 7 | 2612.02762 | SparseGUI: Accelerating Long-Horizon GUI Agents with Learned Sparse Attention | Ma, Qianran 等 | 12-02 | pruning |
| 8 | 2612.02787 | Frozen Vision-Language Models for Low-SWaP Spacecraft Inspection | Welsh, Nicholas A. 等 | 12-02 | quantization |
| 9 | 2612.02850 | Nemotron 3.5 Embed and Rerank: Open State-of-the-Art Models for Multimodal and Multilingual Retrieval | Babakhin, Yauhen 等 | 12-02 | pruning |
| 10 | 2612.02857 | SnapRecall: Real-Time Video Understanding with Cumulative Memory Routing | Jung, Minjoon 等 | 12-02 | other |
| 11 | 2612.02863 | Remembering What Matters: Balanced Memory for Ultra-Long Streaming Videos | Azad, Shehreen 等 | 12-02 | other |
| 12 | 2612.02892 | AdaOPD: Mitigating Language-Style Gap in On-Policy Distillation for Medical VLM Post-Training | Wan, Cheng 等 | 12-02 | knowledge_distillation |
| 13 | 2612.02900 | Layer duplication and redundancy in Bielik models on Polish benchmarks: 4.5B, 7B and 11B | Mojsiejuk, Jakub 等 | 12-02 | pruning |
| 14 | 2612.02983 | PreLat: Prefill States as Latent Messages Between Model Families | Lei, Zhen 等 | 12-02 | other |
| 15 | 2612.02990 | DLA: Decomposed Latent Attention for Looped Language Models | Wu, Zhenhe 等 | 12-02 | other |
| 16 | 2612.03029 | Local Affine Quantization for KV Caches: From Shared Ranges to Prediction Error | Shah, Shrey 等 | 12-02 | quantization |
| 17 | 2612.03091 | Distilling Model-Inherent Reasoning Circuit for Large Language Models | Luo, Wenshui 等 | 12-02 | knowledge_distillation |
| 18 | 2612.03156 | EventBridgeVLM: Always-On Events, On-Demand RGB for Efficient Video-Language Understanding | Lan, Hongbo 等 | 12-02 | other |
| 19 | 2612.03186 | Language-Guided Vision-Token Selection for Communication-Efficient Split Inference of Vision-Language-Action Models | Majima, Takumi 等 | 12-02 | pruning |
| 20 | 2612.03236 | Geometry-Screened Refit-Aware Compression of ReLU Networks | Dhiman, Ravi | 12-02 | other |
| 21 | 2612.03269 | Time Tells Difference: Temporal Mahalanobis-Guided Token Pruning in Large Video-Language Models | Liu, Zhe 等 | 12-02 | pruning |
| 22 | 2612.03270 | Where Compression Hurts: Function-Space Sensitivity for Mixed-Precision Neural Network Quantization | Dhiman, Ravi | 12-02 | quantization |
| 23 | 2612.03308 | CHARM: Compressible Hilbert Order Autoregressive Model for Image Generation | Zhao, Enhan 等 | 12-02 | other |
| 24 | 2612.03340 | Same Component, Different Role: Automatic Role-Aware Circuit Discovery | Raza, Yousaf 等 | 12-02 | pruning |
| 25 | 2612.03406 | MAB-Sparse: Accelerating MLLM Prefill via Modality-Aware Balanced N:M Activation Sparsity | Yang, Yaoxin 等 | 12-02 | pruning |
| 26 | 2612.03585 | Fine-Tuning Large Models on Smaller GPUs: Does Streaming the Model One Layer at a Time (Layer-Streamed QLoRA) Match Standard QLoRA? | Mandal, Ashwini 等 | 12-02 | quantization |
| 27 | 2612.03651 | AutoCache: Agentic Search for LLM Prefix Cache Compression | Chang, Chi-Chih 等 | 12-02 | other |
| 28 | 2612.03679 | LEAN: Lightweight Evidence Extraction for Advanced Context Compression through Goal-aligned Training | Lee, Seungyoon 等 | 12-02 | other |
| 29 | 2612.03818 | Reconstruct to Retain: Reinforced Visual Token Compression via Semantics-Preserving Rewards | Long, Xinwei 等 | 12-02 | other |
| 30 | 2612.03959 | VP-OBS: Visual Token Pruning with Multi-Objective Optimal Brain Surgeon | Wang, Shiwen 等 | 12-02 | pruning |
| 31 | 2612.03969 | Chain-of-Thought Breaks at Small Output Vocabularies While Direct Answers Survive | Fu, Tairan 等 | 12-02 | pruning |
| 32 | 2612.04208 | Compressing a Learned Quadruped Simulator: Accuracy over Long Rollouts and Cost on a CPU | Singh, Joyjeet | 12-03 | quantization |
| 33 | 2612.04218 | Preserving Regularity in Finite-Precision Transformer Approximation | Jiao, Yuling 等 | 12-03 | quantization |
| 34 | 2612.04263 | SparkStreamer: A unified acceleration framework for streaming audio-visual generation | Liu, Yuxi 等 | 12-03 | quantization |
| 35 | 2612.04275 | Who Should Share a Scale? Correction-Aware Token Regrouping for Multimodal KV Cache Quantization | Zhou, Yangchengyu 等 | 12-03 | quantization |

## 二、二、量化 Quantization — 9 篇

| arXiv ID | 论文标题 | 一句话结论 |
|---|---|---|
| 2612.01891 | TranscribePsy-250M: Pareto-Optimal Multilingual Speech Recognition for On-Device Use |  |
| 2612.02787 | Frozen Vision-Language Models for Low-SWaP Spacecraft Inspection |  |
| 2612.03029 | Local Affine Quantization for KV Caches: From Shared Ranges to Prediction Error |  |
| 2612.03270 | Where Compression Hurts: Function-Space Sensitivity for Mixed-Precision Neural Network Quantization |  |
| 2612.03585 | Fine-Tuning Large Models on Smaller GPUs: Does Streaming the Model One Layer at a Time (Layer-Streamed QLoRA) Match Standard QLoRA? |  |
| 2612.04208 | Compressing a Learned Quadruped Simulator: Accuracy over Long Rollouts and Cost on a CPU |  |
| 2612.04218 | Preserving Regularity in Finite-Precision Transformer Approximation |  |
| 2612.04263 | SparkStreamer: A unified acceleration framework for streaming audio-visual generation |  |
| 2612.04275 | Who Should Share a Scale? Correction-Aware Token Regrouping for Multimodal KV Cache Quantization |  |

## 二、三、剪枝 Pruning — 10 篇

| arXiv ID | 论文标题 | 一句话结论 |
|---|---|---|
| 2612.01468 | Pruning Redundant Literals in Tsetlin Machines via Minimal Co-Firing Clauses |  |
| 2612.02762 | SparseGUI: Accelerating Long-Horizon GUI Agents with Learned Sparse Attention |  |
| 2612.02850 | Nemotron 3.5 Embed and Rerank: Open State-of-the-Art Models for Multimodal and Multilingual Retrieval |  |
| 2612.02900 | Layer duplication and redundancy in Bielik models on Polish benchmarks: 4.5B, 7B and 11B |  |
| 2612.03186 | Language-Guided Vision-Token Selection for Communication-Efficient Split Inference of Vision-Language-Action Models |  |
| 2612.03269 | Time Tells Difference: Temporal Mahalanobis-Guided Token Pruning in Large Video-Language Models |  |
| 2612.03340 | Same Component, Different Role: Automatic Role-Aware Circuit Discovery |  |
| 2612.03406 | MAB-Sparse: Accelerating MLLM Prefill via Modality-Aware Balanced N:M Activation Sparsity |  |
| 2612.03959 | VP-OBS: Visual Token Pruning with Multi-Objective Optimal Brain Surgeon |  |
| 2612.03969 | Chain-of-Thought Breaks at Small Output Vocabularies While Direct Answers Survive |  |

## 二、四、知识蒸馏 Knowledge Distillation — 3 篇

| arXiv ID | 论文标题 | 一句话结论 |
|---|---|---|
| 2612.02732 | HAViST: Heterogeneous Audio-Visual Spatial-Temporal Distillation |  |
| 2612.02892 | AdaOPD: Mitigating Language-Style Gap in On-Policy Distillation for Medical VLM Post-Training |  |
| 2612.03091 | Distilling Model-Inherent Reasoning Circuit for Large Language Models |  |

## 二、五、其他 Other — 13 篇

| arXiv ID | 论文标题 | 一句话结论 |
|---|---|---|
| 2612.01267 | How Do RNNs and Transformers Divide Labor in Hybrid Language Models? |  |
| 2612.02359 | Ocula: Active Sparse Perception Makes Better Visual Encoders |  |
| 2612.02686 | QUOTE: Query-Anchored Unbalanced Optimal Transport for Efficient Video Temporal Grounding |  |
| 2612.02857 | SnapRecall: Real-Time Video Understanding with Cumulative Memory Routing |  |
| 2612.02863 | Remembering What Matters: Balanced Memory for Ultra-Long Streaming Videos |  |
| 2612.02983 | PreLat: Prefill States as Latent Messages Between Model Families |  |
| 2612.02990 | DLA: Decomposed Latent Attention for Looped Language Models |  |
| 2612.03156 | EventBridgeVLM: Always-On Events, On-Demand RGB for Efficient Video-Language Understanding |  |
| 2612.03236 | Geometry-Screened Refit-Aware Compression of ReLU Networks |  |
| 2612.03308 | CHARM: Compressible Hilbert Order Autoregressive Model for Image Generation |  |
| 2612.03651 | AutoCache: Agentic Search for LLM Prefix Cache Compression |  |
| 2612.03679 | LEAN: Lightweight Evidence Extraction for Advanced Context Compression through Goal-aligned Training |  |
| 2612.03818 | Reconstruct to Retain: Reinforced Visual Token Compression via Semantics-Preserving Rewards |  |

## 六、四维评分（1–10）

评分维度：精度效果 / 压缩倍率 / 创新性 / 可复现性。量化 9 篇附评分依据；其余 26 篇依据较简。

| arXiv ID | 标题(简) | 精度 | 压缩 | 创新 | 复现 | 依据 |
|---|---|:---:|---:|---:|---:|---|
| 2612.01267 | How Do RNNs and Transformers | 9 | 9 | 8 | 7 | 宏观一致率98.78/98.80% |
| 2612.01468 | Pruning Redundant Literals i | 7 | 8 | 7 | 5 | 精度与基线无统计差异 |
| 2612.01891 | TranscribePsy | 9 | 8 | 6 | 8 | WER 8.02全面领先同规模；0.6B→250M+Q8_0/6-bit；工程报告性质；Q8_0一致率1.00几乎无损复现 |
| 2612.02359 | Ocula: Active Sparse Percept | 7 | 8 | 7 | 5 | 6/8基准超稀疏均匀 |
| 2612.02686 | QUOTE: Query-Anchored Unbala | 8 | 9 | 8 | 7 | +3.93 vs ToMe同预算 |
| 2612.02732 | HAViST: Heterogeneous Audio- | 9 | 8 | 8 | 5 | AVE 83.0% |
| 2612.02762 | SparseGUI: Accelerating Long | 8 | 8 | 8 | 5 | strict accuracy 48.9%匹配稠密 |
| 2612.02787 | SAM3航天 | 6 | 6 | 5 | 7 | AP 0.390低于YOLO11n 0.055；INT8减半/剪枝30%；部署评测为主方法贡献有限；INT8变慢复现，剪枝无损依赖适配流程未复现 |
| 2612.02850 | Nemotron 3.5 Embed and Reran | 9 | 8 | 7 | 5 | RTEB/ViDoRe双榜首 |
| 2612.02857 | SnapRecall: Real-Time Video  | 8 | 8 | 7 | 6 | 79.5/60.4超StreamTTT |
| 2612.02863 | Remembering What Matters: Ba | 9 | 8 | 8 | 6 | +12.4创SOTA、44小时稳定 |
| 2612.02892 | AdaOPD: Mitigating Language- | 8 | 6 | 7 | 5 | RadCliQ 0.931 vs 0.726 |
| 2612.02900 | Layer duplication and redund | 7 | 5 | 8 | 6 | 层重复+5.63pp |
| 2612.02983 | PreLat: Prefill States as La | 7 | 9 | 9 | 6 | 超发送方文本基线 |
| 2612.02990 | DLA: Decomposed Latent Atten | 8 | 8 | 8 | 5 | 任务分+2.29 |
| 2612.03029 | LAQ KV量化 | 9 | 7 | 8 | 7 | 4-bit PPL惩罚≤0.19且跨8模型；KV 4-bit/2-bit；预测误差归因+centring新视角；demo复现centring机制，2-bit分组结论相反已注明 |
| 2612.03091 | Distilling Model-Inherent Re | 8 | 6 | 8 | 5 | pass@1 77.26% |
| 2612.03156 | EventBridgeVLM: Always-On Ev | 8 | 9 | 9 | 5 | 53.7 vs 54.2且0.3FPS |
| 2612.03186 | Language-Guided Vision-Token | 8 | 9 | 8 | 6 | 90%删token成功率79.9%(随机≤0.4%) |
| 2612.03236 | Geometry-Screened Refit-Awar | 8 | 7 | 7 | 6 | RMSE 0.01603优于5基线 |
| 2612.03269 | Time Tells Difference: Tempo | 8 | 9 | 8 | 5 | 25%预算精度保留101.0%反超基线 |
| 2612.03270 | 函数空间敏感度 | 7 | 6 | 8 | 6 | INT4高保真并给出适用边界；混合精度分配；函数空间敏感度一阶理论(ρ≈0.94-0.99)；本机方向复现ρ=0.35，混合精度未复现 |
| 2612.03308 | CHARM: Compressible Hilbert  | 9 | 9 | 9 | 5 | ImageNet-256 FID 1.64 |
| 2612.03340 | Same Component, Different Ro | 7 | 7 | 8 | 5 | 加权剪枝率+9.6pp |
| 2612.03406 | MAB-Sparse: Accelerating MLL | 8 | 7 | 7 | 6 | 保留率超基线2.4-3.95pp |
| 2612.03585 | Layer-Streamed QLoRA | 8 | 7 | 7 | 8 | 12配置基准与标准QLoRA持平(差≤0.0099)；峰值3x；层流式QLoRA系统对比；RSS实测4.2x同向 |
| 2612.03651 | AutoCache: Agentic Search fo | 8 | 10 | 9 | 5 | RULER 32K上291.1x KV压缩 |
| 2612.03679 | LEAN: Lightweight Evidence E | 8 | 8 | 7 | 6 | 5基准有竞争力RAG精度 |
| 2612.03818 | Reconstruct to Retain: Reinf | 9 | 8 | 8 | 6 | 40%保留率67.70反超未压缩67.57 |
| 2612.03959 | VP-OBS: Visual Token Pruning | 8 | 8 | 8 | 6 | 50%保留率84.36 vs 84.72 |
| 2612.03969 | Chain-of-Thought Breaks at S | 7 | 6 | 8 | 7 | 崩溃阈值checkpoint间差28倍 |
| 2612.04208 | 四足仿真器压缩 | 8 | 6 | 7 | 6 | 368步保留95.2%技能(预注册)；INT8+剪枝；长程rollout评估协议；方法论复现，真机95.2%未复现并注明 |
| 2612.04218 | 有限精度理论 | 7 | 8 | 9 | 7 | 逼近最优差log因子、匹配minimax指数；统一O(log(1/ε))-bit定点；首个有限精度+正则保持构造；数值验证2^{-b}衰减与Lipschitz保持 |
| 2612.04263 | SparkStreamer | 8 | 9 | 9 | 6 | 4步去噪流式质量保持；22x/23.3x加速、权重66→47.6GB、单卡33B；量化作为训练阶段+统一流式框架；MXFP8可用复现，QAT收益与加速数字未复现 |
| 2612.04275 | CATR分组 | 8 | 8 | 7 | 7 | 3.31-bit达更高平均精度；省14.0-24.9%位宽；Jensen偏差校正与分组耦合分析；INT2误差-22.5%方向复现 |

---
## 七、整体分析

**窗口主题分布**：35 篇新增中量化 9 篇、剪枝/稀疏 10 篇、知识蒸馏 3 篇、其他压缩方向 13 篇。
"其他"类中 token 剪枝/视觉 token 压缩（6 篇：03186/03269/02359/02686/03156/03818）与 KV/记忆压缩
（6 篇：02762/02857/02863/02990/03308/03651）占主体，反映当前模型压缩研究重心正从"权重量化"转向
"推理时上下文/记忆管理"。

**量化方向亮点**：
1. **KV 缓存量化机理研究深化**（03029 LAQ 预测误差归因、04275 CATR 分组耦合、04208 长程 rollout 协议）——
   共识是"低比特 KV 量化的误差本质需从注意力结构理解，而非数值范围"；
2. **量化进入训练流水线**（04263 MXFP8 QAT、03585 层流式 QLoRA），与"量化即可学习阶段"框架化；
3. **理论补齐**（04218 首个有限精度+正则保持构造；03270 敏感度一阶理论给出 INT2 失效边界）；
4. **端侧部署实证**（01891 Q8_0 RTF 0.026-0.075、02787 INT8 无 kernel 反变慢）——内存收益与速度收益的
   条件性被反复强调。

**本机复现摘要（9 篇量化，Qwen3-0.6B，CPU）**：scripts/quantization/<arxiv_id>/ 下 9 个 demo 全部实际运行。
复现成功：LAQ centring 4 层误差全降（0.0528→0.0216）、CATR INT2 −22.5%、函数空间敏感度排序优势
（ρ=0.35 vs −0.24）、Q8_0 一致率 1.00、MXFP8 PTQ 一致率 1.00、有限精度 2^{-b} 衰减与 Lipschitz 保持、
Layer-Streamed QLoRA RSS 4.2x（4.58→1.09 GiB）、INT8 无 kernel 变慢（5.6x）。
**如实报告的未复现项**：03270 混合精度分配优势（小样本未复现）、04208 真机 95.2% 技能保留（玩具环境
仅复现方法论）、02787 剪枝 30% 无损（依赖适配流程）、04263 QAT 恢复（PTQ 已无损无可恢复对象）、
03029 2-bit token-group 优势（本模型相反，论文亦承认分组随模型而异）。

**逐日相关数核验**：窗口原始相关 77 = 历史重复 42 + 新增 35；逐日 40/33/4。相邻窗口外日期条目已在扫描时
作为阳性对照验证分页完整性。三个分类页（cs.LG/CL/CV + AI/AR）的 new 与 cross-list 均完整覆盖。

---
## 八、检索证据

- 入口：arxiv.org/list/cs.{LG,CL,CV,AI,AR}/new 与 /recent（含 show 分页与 cross-lists），主数据源为官方 HTML 页面；
- 每篇候选打开 /abs/<id> 以 Submission history 的 v1 时间归日（公告日期不替代 submittedDate）；
- 全文：官方 HTML（ar5iv 镜像交叉核验），证据文件 digests/<id>.txt 与 fulltext/<id>.txt 留存于运行机；
- 未使用 export.arxiv.org/api/query 及任何 submittedDate API 查询。

> 本日报覆盖 2026-12-01~2026-12-03 三天窗口，后续运行将自动回查遗漏。