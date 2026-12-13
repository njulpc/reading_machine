# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-13
- **运行日（R）**: 2026-12-14（本地时区 Asia/Shanghai，凌晨运行）
- **检索窗口**: R-3 ~ R-1 = 2026-12-11 ~ 2026-12-13（三个完整自然日，按 v1 真实提交时间归入）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-14

> **本轮窗口无新增量化（weight/KV 数值量化）论文**：11 篇新增全部为剪枝/蒸馏/高效推理与表示压缩方向，按规范全部只做基础分析（三节）；无 Qwen3-0.6B 量化复现任务，scripts/quantization 不保留任何历史复现。

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 67 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1071 个 |
| 本次三天窗口按 v1 归类的相关候选 | 11 篇 |
| 窗口内与历史重复的 ID（已排除） | 0 个 |
| 本次新增分析 | 11 篇 |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

**窗口内相关候选逐日分布（按 v1 提交日）**：

- 2026-12-11: 11 篇（窗口内全部相关候选的 v1 均在当日）
- 2026-12-12: 0 篇 —— 截至运行时 arXiv 官方网页未检出（见下方公告时点说明）
- 2026-12-13: 0 篇 —— 截至运行时 arXiv 官方网页未检出（同上）

**窗口相关总数 11 = 本次新增 11 + 历史重复 0**；历史重复为 0，excluded_duplicate_ids 为空列表（见 metadata/2026-12/papers_index.json）。

检索证据：完整扫描 arXiv 官方 HTML 分类页 cs.LG / cs.CL / cs.CV / cs.AI / cs.AR 的 new 与 recent 列表（含 cross-lists 与 show 分页，共留存 210 个列表页快照，覆盖公告日 2026-12-07 ~ 2026-12-11，合计 4216 条列表记录），并抓取 921 篇 /abs 详情页核对 Submission history 的 v1 真实提交时间，其中 v1 落入窗口者 123 篇，逐一语义复核后 确认 11 篇模型压缩相关。

**关于 2026-12-12 / 12-13 两日的说明（非"公开相关为 0"，而是"尚未公告"）**：运行时刻为周一 00:11（Asia/Shanghai），arXiv 最近一期公告为 Fri 11 Dec（美东周四）批次；覆盖 12-12/12-13 提交的公告要到 Mon 14 Dec 09:00（Asia/Shanghai）才发布，故窗口后两日按规范记"截至运行时 arXiv 官方网页未检出"。已完整扫描的分类页与覆盖证据：cs.LG/cs.CL/cs.CV/cs.AI/cs.AR 的 new 与 recent 全部快照（210 个文件，最新日期组均为 Fri 11 Dec，并以窗口外相邻日 Thu 10 Dec 条目作阳性对照确认分页无缺失）。这两日的新增将由下一轮三天窗口自动回查。

## 二、分类概览

| 类别 | 篇数 | 其中精读 |
|---|---|---|
| quantization | 0 | 0 |
| pruning | 1 | 0 |
| knowledge_distillation | 4 | 0 |
| other | 6 | 0 |
| **合计** | **11** | **0** |

## 三、完整论文表（精度 / 压缩 / 创新 / 复现 均为 1–10 分）

| arXiv | 标题 | 类别 | 级别 | v1 提交 | 精度 | 压缩 | 创新 | 复现 | 一句话结论 |
|---|---|---|---|---|---|---|---|---|---|
| 2612.17189 | Weighted Copula-Veto for Robust and Efficient Layer Prunin… | pruning | 基础分析 | 2026-12-11 | 7 | 8 | 7 | 5 | CoVeR：用 Copula 融合多指标的"保守否决"选出可剪层，再用自适应低秩模块重构被剪层动态，LLaMA2/Qwen3 在 20–60% 层稀疏下保持 SOTA 竞争力且可训练参数省约 4×。 |
| 2612.17024 | DoS-VLA: Distilling Optimized Safety Policies into Vision-… | knowledge_distillation | 基础分析 | 2026-12-11 | 7 | 5 | 7 | 5 | DoS-VLA：两阶段把 CBF-QP 安全教师（RL 自适应引导强度）经事件感知流匹配蒸馏进 VLA 学生，无特权几何信息下 SafeLIBERO 安全成功率 66.94%、任务成功率 81.00%。 |
| 2612.17052 | Diagnose Before You Distill: Few-Step World-Action Models … | knowledge_distillation | 基础分析 | 2026-12-11 | 8 | 6 | 8 | 6 | 先诊断少步推理三大失效（条件失配、单步 CFG 过强、纯噪声端点速度失准）再做免训练修正，挽回最多 96% 性能损失；修正后 LingBot-VA 以 10.3× 加速反超蒸馏学生 4.6 点。 |
| 2612.17319 | On-Policy Self Distillation As Automatisation: When and Wh… | knowledge_distillation | 基础分析 | 2026-12-11 | 6 | 5 | 8 | 6 | 用 V-信息框架解释 on-policy 自蒸馏"思维坍缩"：特权上下文越长越相关剪得越多，以模型自身 rollout 为特权时坍缩最强；还揭示学生会继承教师对上下文的信任而易被误导。 |
| 2612.17344 | SoPhy: Physically Plausible Video Generation via Self-Dist… | knowledge_distillation | 基础分析 | 2026-12-11 | 7 | 5 | 7 | 5 | SoPhy：把视频扩散模型改造为关键帧插值教师，通过对齐中间特征成对关系将"物理合理性"自蒸馏给无条件学生，EMA 更新教师持续获益。 |
| 2612.17062 | From Contrastive Embeddings to Generative Manifolds: Vocab… | other | 基础分析 | 2026-12-11 | 8 | 9 | 9 | 6 | IsoLM：SLM 以冻结对比语义流形（ZCA 白化+球面归一化+残差适配器+偏置 MLP）替换词表嵌入/解嵌入矩阵，4.77M 参数模型以 4.6× 更小体积全面超过 22M Scratch 基线，罕见词 PPL 最高改善 1495×。 |
| 2612.17080 | LoopExit: Prefill Early Exit with Cache Sharing for Looped… | other | 基础分析 | 2026-12-11 | 8 | 8 | 8 | 5 | LoopExit：循环 Transformer 的 prefill 中途退出+各层共享 midpoint KV+末端局部窗口，prefill 计算与常驻 KV 近乎减半，128K TTFT 加速 1.92–1.98×，解码 PPL 反而降 1.1–1.4%。 |
| 2612.17084 | Fixed Memory, Long Context: Semantic Gravity Fields for Un… | other | 基础分析 | 2026-12-11 | 9 | 10 | 9 | 5 | SGF：免训练固定约 19MB 语义重力场替代 KV cache，RULER 128K 得 87.1（全量 KV 72.5），外推至 4M tokens 仍有 82.4（全量 KV 需 25.8GB），为免训练方法中 1M/2M 最高分。 |
| 2612.17137 | Latency Tolerant Integration of High-Bandwidth Flash for C… | other | 基础分析 | 2026-12-11 | 7 | 8 | 7 | 4 | HBFetch：MoE 专家常驻 HBF、选中专家经 copy list 由 GPU 触发在执行前迁回 HBM，单卡服务 5.8× 更大模型，15–52 tok/s，解码吞吐较 PCIe 专家卸载高 7.96×。 |
| 2612.17232 | EfficientStream: Towards Real-Time Streaming Video Underst… | other | 基础分析 | 2026-12-11 | 8 | 8 | 7 | 6 | EfficientStream：流式视频 LLM 缓存而非重建上下文、混合模型仅从注意力层驱逐旧 chunk 到磁盘并可回灌，GPU 上 2.6× 加速，iPhone 17 Pro 直播一小时仅耗 8% 电量、TTFT 0.12s。 |
| 2612.17316 | VOLT: 3D Medical Foundation Model for Volumetric Latent To… | other | 基础分析 | 2026-12-11 | 8 | 7 | 8 | 4 | VOLT：免报告两阶段预训练 3D 医学 FM——深度洗牌重建+加性二值球面量化(ABSQ)把体数据压成紧凑码字，重构 PSNR 较 MedVAE +4.19dB，冻结编码器下游分割/VQA/报告全面改善。 |

## 四、评分依据

- **2612.17189**（pruning）：20–60% 稀疏下 SOTA/竞争力（精度7）；层剪枝直接墙钟加速（压缩8）；Copula 否决+低秩重构组合新（创新7）；摘要无代码（复现5）
- **2612.17024**（knowledge_distillation）：学生 SSR 66.94 反超教师 64.25（精度7）；蒸馏为手段、压缩非目标（压缩5）；CBF-QP 教师+事件感知流匹配（创新7）；仿真+双阶段，复现门槛中等（复现5）
- **2612.17052**（knowledge_distillation）：免训练修正挽回至多 96% 损失、反超学生 4.6 点（精度8）；10.3× 加速（压缩6）；先诊断后修正范式（创新8）；修正机制明确可迁移（复现6）
- **2612.17319**（knowledge_distillation）：机制分析论文无统一基准表（精度6）；非压缩方法（压缩5）；V-信息+认知科学框架与新失效模式（创新8）；理论框架可检验（复现6）
- **2612.17344**（knowledge_distillation）：物理合理性超表示对齐基线（精度7）；非压缩方法（压缩5）；同体自蒸馏插值教师（创新7）；大规模预训练依赖（复现5）
- **2612.17062**（other）：4.77M 全面超 22M Scratch（精度8）；词表矩阵消除、16.9× 体积缩减（压缩9）；词汇自由输出头（创新9）；冻结编码器公开可得（复现6）
- **2612.17080**（other）：解码 PPL 反降 1.1–1.4%（精度8）；KV/prefill 近乎减半+TTFT≈2×（压缩8）；midpoint 退出+共享 KV（创新8）；需改造注意力路径（复现5）
- **2612.17084**（other）：RULER 128K 87.1 vs 全量 72.5、4M 外推 82.4（精度9）；19MB vs 25.8GB 三个数量级（压缩10）；语义重力场+轨道记忆（创新9）；工程系统复杂（复现5）
- **2612.17137**（other）：单卡服务 5.8× 模型 15–52 tok/s（精度7）；容量扩展+7.96× 吞吐（压缩8）；copy list+干扰调度（创新7）；依赖 HBF 硬件（复现4）
- **2612.17232**（other）：同精度 2.6× 加速、OVO-Timing F1+7.8%（精度8）；缓存/驱逐/回灌大幅省算（压缩8）；答案后时序纠偏训练（创新7）；代码与模型将发布（复现6）
- **2612.17316**（other）：下游分割/VQA/报告全面上涨（精度8）；ABSQ 紧凑潜码字（压缩7）；免报告两阶段+ABSQ（创新8）；医学数据与预训练规模门槛（复现4）

## 五、量化复现汇总（Qwen3-0.6B）

本轮窗口新增量化论文为 0 篇，无复现任务；scripts/quantization 目录为空（不含历史复现与工具），下轮窗口出现量化论文时按规范重建复现。

## 六、主题观察

1. **"免训练/免重构"成为本轮最强音**：SGF（免训练替代 KV cache）、Diagnose-Before-Distill（免训练修正挽回 96% 损失）、LoopExit（免参数改写骨干）都在绕开重训/加参的老路。
2. **KV cache 的替代表示爆发**：语义场（SGF）、midpoint 共享（LoopExit）、磁盘回灌（EfficientStream）、HBF 分层（HBFetch）四条路线同屏，系统-算法协同继续深化。
3. **嵌入/词表矩阵成为 SLM 压缩新靶点**：IsoLM 用冻结语义流形换掉 V×d 矩阵，罕见词 PPL 三个数量级改善提示"大词表税"有结构性解法。
4. **蒸馏研究在"机制化"**：OPSD 用 V-信息解释思维坍缩并揭示安全风险，与上一轮 ResiSight/CARE-OPD 的调控化/超越化形成连续谱。

## 七、遗留与说明

- 本轮为 0 量化论文日：日报、metadata 均如实记录 new_papers_count=11（全部基础分析）、量化精读与复现为 0。
- 全部 11 篇分析仅基于摘要与 abs 页元数据（全文未逐篇精读），数字均引自摘要，已在各 tech_analysis.md 注明证据边界。
- 12-12/12-13 两日的新增将由下一轮（R=2026-12-15）三天窗口自动回查补登。
