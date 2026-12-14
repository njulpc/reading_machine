# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-14
- **运行日（R）**: 2026-12-15（本地时区 Asia/Shanghai，凌晨运行）
- **检索窗口**: R-3 ~ R-1 = 2026-12-12 ~ 2026-12-14（三个完整自然日，按 v1 真实提交时间归入）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-15

> **本轮窗口新增量化（weight/KV 数值量化方法）论文为 0 篇**：3 篇新增均为蒸馏/高效系统方向，全部只做基础分析（三节）；无 Qwen3-0.6B 量化复现任务，scripts/quantization 不保留任何历史复现。

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 68 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1082 个 |
| 本次三天窗口按 v1 归类的相关候选 | 3 篇 |
| 窗口内与历史重复的 ID（已排除） | 0 个 |
| 本次新增分析 | 3 篇 |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

**窗口内相关候选逐日分布（按 v1 提交日）**：

- 2026-12-12: 3 篇（窗口内全部相关候选的 v1 均在当日 00:00–02:59）
- 2026-12-13: 0 篇 —— 截至运行时 arXiv 官方网页未检出（见下方公告时点说明）
- 2026-12-14: 0 篇 —— 截至运行时 arXiv 官方网页未检出（同上）

**窗口相关总数 3 = 本次新增 3 + 历史重复 0**；excluded_duplicate_ids 为空列表（见 metadata/2026-12/papers_index.json）。

检索证据：完整扫描 arXiv 官方 HTML 分类页 cs.LG / cs.CL / cs.CV / cs.AI / cs.AR 的 new 与 recent 列表（含 cross-lists 与分页，留存 29 个列表页快照；new 页公告日为 Monday, 14 December 2026，recent 页日期组覆盖 12-08 ~ 12-14，共 936 条条目记录），并抓取 605 篇 /abs 详情页核对 Submission history 的 v1 真实提交时间，其中 v1 落入窗口者 93 篇，逐一语义复核后确认 3 篇模型压缩相关。

**关于窗口后两日（12-13 / 12-14）未检出的说明**：运行时刻为周一 00:10（Asia/Shanghai），最新一期公告为 Sun 13 Dec 20:00 ET（即 CST 周一 09:00 的 Monday, 14 December 批次）；该批次中 93 篇 v1=12-12、426 篇 v1=12-11（上周五批次 cross-list 延续）、其余为更早 v1；v1=12-13/12-14 的论文需等待 Mon 14 Dec 20:00 ET（Tue 15 Dec 09:00 CST）公告，将由下一轮（R=2026-12-16）三天窗口自动回查。这是"尚未公告"而非"公开相关为 0"。

**重要结构性发现（窗口外孤儿论文，未纳入本分支）**：Monday 14 Dec 批次携带了 426 篇 v1=2026-12-11（10:07–23:59）的论文——它们的 v1 属于昨日（R=12-14 运行）窗口，但在昨日运行时该批次尚未公告；按今日固定窗口（12-12~12-14）规则它们又不属于今日窗口，按"分支无窗口外成果"的验证规则不得带入。其中压缩相关论文多达 26 篇（清单见第七节），含 DartMoQP（MoE 混合精度量化+剪枝）、Downshift（动态 KV 精度）、TailKeep（视觉 KV 压缩）、4-Bit 量化安全性、量化 MLLM 偏差、极端低比特训练等高质量量化工作。建议择机做一次 one-shot 补登分支。

## 二、分类概览

| 类别 | 篇数 | 其中精读 |
|---|---|---|
| quantization | 0 | 0 |
| pruning | 0 | 0 |
| knowledge_distillation | 1 | 0 |
| other | 2 | 0 |
| **合计** | **3** | **0** |

## 三、完整论文表（精度 / 压缩 / 创新 / 复现 均为 1–10 分）

| arXiv | 标题 | 类别 | 级别 | v1 提交 | 精度 | 压缩 | 创新 | 复现 | 一句话结论 |
|---|---|---|---|---|---|---|---|---|---|
| 2612.18933 | There and Back Again: Higher-Order Bidirectional Consisten… | knowledge_distillation | 基础分析 | 2026-12-12 | 8 | 6 | 8 | 5 | JBiFM：给双向流匹配加一个 teacher-forced 高阶一致性项，把模型在自身步到达的重建状态上的速度对齐回真实状态，4 步重建 SSIM 较 BiFM +16.9 点、蒸馏 SD3-Medium 1 步 FID −7.52。 |
| 2612.18764 | Algorithm-Architecture-Front-End Co-Design for Streaming K… | other | 基础分析 | 2026-12-12 | 7 | 7 | 6 | 5 | 无 NPU IoT 微控制器上的 KWS/barge-in 协同设计：因果 INT8 QAT + 二元 KL 蒸馏 + INT8 SIMD 位掩码环形缓冲，3.83 MMAC/s 干翻重 5.43–21.02× 的基线，状态全部压进 22.74 KiB SRAM。 |
| 2612.18973 | TAME: Training-Free Approximate Multiplier Error Compensat… | other | 基础分析 | 2026-12-12 | 7 | 7 | 7 | 6 | TAME：为每个近似 GEMM 学一组 scale/bias（小校准集闭式回归、免训练），首次把整数近似乘法器带进十亿参数 LLM——Llama-2-7B 校准 1.4 小时几乎无损，AxM 核面积/延迟/功耗最多降 24.0%/19.8%/34.9%。 |

## 四、评分依据

- **2612.18933**（knowledge_distillation）：4 步 SSIM +16.9 点、1 步 FID −7.52（精度8）；少步生成约 4× 级加速（压缩6）；teacher-forced 高阶项思路新（创新8）；需完整训练流水线（复现5）
- **2612.18764**（other）：GSC v2 94.27% 领先 5.43–21.02× 基线（精度7）；状态全进 22.74 KiB SRAM 的端侧压缩部署（压缩7）；三层协同工程创新（创新6）；依赖特定 MCU 工具链（复现5）
- **2612.18973**（other）：Llama-2-7B 校准 1.4h 几乎无损（精度7）；AxM 核功耗最多 −34.9%（压缩7）；免训练闭式补偿首创（创新7）；校准集+回归即可复现（复现6）

## 五、量化复现汇总（Qwen3-0.6B）

本轮窗口新增量化论文为 0 篇，无复现任务；scripts/quantization 目录为空（不含历史复现与工具），下轮窗口出现量化论文时按规范重建复现。

## 六、主题观察

1. **周一批次结构特殊**：本批次新论文（v1=12-12）仅 93 篇且压缩密度低，压缩主力全部压在上周末提交（v1=12-11 深夜）的 426 篇里——周末效应明显。
2. **"免训练"延续为热词**：TAME 免训练补偿近似乘法器、与上一轮的免训练 KV 替代/免训练修正一脉相承。
3. **端侧与硬件协同占比上升**：KWS 微控制器协同设计、AxM 误差补偿都是"算法-硬件"联合优化的代表，评估指标从精度扩展到功耗/面积/延迟。
4. **少步生成蒸馏持续演进**：JBiFM 从"状态失配"角度改进 BiFM，与昨日 Diagnose-Before-Distill 形成"诊断—改造"呼应。

## 七、遗留与说明

### 7.1 窗口外孤儿论文清单（v1 ≤ 2026-12-11，于 Monday 14 Dec 批次才公告；未纳入本分支）

| arXiv | 标题 | v1 提交 |
|---|---|---|
| 2612.17349 | Not All Linguistic Capabilities Degrade Equally Under Quantization | 2026-08-30 |
| 2612.17467 | DSALT: Sparse Attention with Adaptive Windows and Landmarks | 2026-10-25 |
| 2612.17470 | FitKV: Fitting the KV Cache Budget to Each Input | 2026-10-27 |
| 2612.17516 | Energy-Efficient GenAI Inference via Hybrid Stochastic Computing | 2026-12-10 |
| 2612.17562 | Accelerating Learned Sparse Attention via Low-bit Indexing | 2026-12-11 |
| 2612.17774 | Distilling Tabular Outlier Foundation Models into Efficient Logic Circuits | 2026-12-11 |
| 2612.17862 | Where Does 4-Bit Quantization Break the Safety of VLMs? | 2026-12-11 |
| 2612.17917 | QuantEL: Quantization-Informed Activation Editing for Hallucination Mitigation | 2026-12-11 |
| 2612.17971 | DILUT: Difference-Indexed Look-Up Tables for Efficient Image Restoration | 2026-12-11 |
| 2612.18027 | Accelerating Tiled Programs with Lazy Hardware (De)compression | 2026-12-11 |
| 2612.18060 | Downshift: Workload-Adaptive LLM Serving with Dynamic KV Precision | 2026-12-11 |
| 2612.18138 | Budget-Constrained Pruning through a Bilevel Continuous Relaxation | 2026-12-11 |
| 2612.18158 | ActiViM: From Visual Compression to Active Memory for Agents | 2026-12-11 |
| 2612.18162 | Energy-Efficient Inference on Mixed-Precision Accelerator Systems | 2026-12-11 |
| 2612.18185 | Convergence-Aware Temporal Exit for Efficient SNN Inference | 2026-12-11 |
| 2612.18227 | Separating Components of Adjacent-Layer KV Dependencies for KV Cache Compression | 2026-12-11 |
| 2612.18252 | DartMoQP: Mixed-Precision Quantization and Pruning of MoE Models | 2026-12-11 |
| 2612.18304 | StrataMem: Heterogeneous Memory Abstractions for Streaming Video Reasoning | 2026-12-11 |
| 2612.18371 | Discrete Weight Updates for Extreme Low-Bit Training without Master Weights | 2026-12-11 |
| 2612.18394 | TailKeep: Query-Agnostic Visual KV-Cache Compression via Spectral-Tail Selection | 2026-12-11 |
| 2612.18487 | Query-Aware Visual Compression for Efficient 3D-VLMs | 2026-12-11 |
| 2612.18572 | Certified Frame Pruning for CTC-Based Speech and Text Recognition | 2026-12-11 |
| 2612.18591 | Bias in Quantized MLLMs: Abstention Shifts and Output Instability | 2026-12-09 |
| 2612.18623 | Sparse Mixture of Experts for Accelerating Interatomic Potentials | 2026-12-11 |
| 2612.18699 | Pretraining Loss Landscape Predicts Downstream Performance of Quantized LLMs | 2026-12-11 |
| 2612.18712 | AAFT: Anatomy-Aware Federated Fine-Tuning for Communication-Efficient VLM Adaptation | 2026-12-11 |

### 7.2 其他说明

- 本轮为 0 量化论文日：日报与 metadata 如实记录 new_papers_count=3（全部基础分析）。
- 3 篇分析仅基于摘要与 abs 页元数据，数字均引自摘要，证据边界已在各 tech_analysis.md 注明。
- 历史去重集口径修正：2026-07 月早期分支（如 arxiv-daily-2026-07-29）的 tech_analysis.md 存放在 papers/YYYY-MM/<arxiv_id>/ 下（无类别子目录），本轮正则已兼容两种路径，历史已分析 ID 集合修正为 1082 个（含 12-14 分支新增的 11 篇）。
