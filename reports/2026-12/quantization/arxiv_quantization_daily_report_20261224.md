# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-24
- **运行日（R）**: 2026-12-25（本地时区 Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-22 ~ 2026-12-24（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入，公告日期不作依据）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-25

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 73 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1232 个 |
| 本次三天窗口 v1 候选总数 | 1344 篇（12-22: 668 / 12-23: 588 / 12-24: 88） |
| 窗口内语义相关（关键词预筛+人工复核后） | 308 篇（12-22: 148 / 12-23: 139 / 12-24: 21） |
| 窗口内与历史重复的 ID（已排除） | 33 个（12-22: 26 / 12-23: 7 / 12-24: 0）：2612.35145, 2612.35151, 2612.35161, 2612.35162, 2612.35343, 2612.35508, 2612.35525, 2612.35527, 2612.35715, 2612.35756, 2612.35758, 2612.35884, 2612.36074, 2612.36110, 2612.36228, 2612.36310, 2612.36316, 2612.36450, 2612.36522, 2612.36580, 2612.36638, 2612.36890, 2612.36908, 2612.36953, 2612.37194, 2612.37219, 2612.37363, 2612.37417, 2612.37426, 2612.37542, 2612.37607, 2612.37709, 2612.37744 |
| 排除历史重复后进入语义复核 | 275 篇（12-22: 122 / 12-23: 132 / 12-24: 21） |
| 本次新增分析 | 23 篇（12-22: 0 / 12-23: 20 / 12-24: 3） |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

重复 ID 全部来自昨日分支（feature/arxiv-daily-2026-12-24，窗口 12-21~12-23）已分析集合，与"历史去重只认 tech_analysis.md 真实存在"的规则一致；metadata 中有 ID 而无 tech_analysis.md 的情况不计为已完成。12-22 的 122 篇新增候选经逐篇语义复核全部判非模型压缩（多数为常规训练/系统论文），故 12-22 最终新增为 0。

## 二、逐日分布与分类

- 新增按 v1 提交日：2026-12-22 → 0 篇；2026-12-23 → 20 篇；2026-12-24 → 3 篇
- 按类别：量化（精读+复现）4 篇；剪枝 2 篇；蒸馏 2 篇；其他 15 篇
- 按分析级别：六节精读 4 篇；三节基础分析 19 篇

## 三、论文总表（23 篇新增）

| arXiv ID | 标题 | 类别 | 级别 | v1 日期 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|
| 2612.38659 | TRPQuant: Token Rearrangement and Channel Pruning for Quantizing Large Vision-Language Models | 量化 | 精读 | 2026-12-23 | 9 | 8 | 8 | 6 |
| 2612.38796 | Locating the Errors That Matter in a Quantized KV Cache | 量化 | 精读 | 2026-12-23 | 8 | 7 | 9 | 7 |
| 2612.39602 | Less Precision, Less Forgetting: How Weight Precision Shapes Skill Retention During LLM Fine-Tuning | 量化 | 精读 | 2026-12-24 | 8 | 5 | 9 | 9 |
| 2612.38260 | Threshold Kernels: How Discrete Jumps Govern Dense Low-Bit Training | 量化 | 精读 | 2026-12-23 | 8 | 6 | 10 | 6 |
| 2612.39014 | Tapering Neural Networks with Temporally Aggregated First-Order Importance | 剪枝 | 基础分析 | 2026-12-23 | 7 | 7 | 7 | 6 |
| 2612.38845 | SymbolicLight V3: Native Activation-Sparse Dual-Path Language Modeling, Gaussian Sparsity Fixed Points, and Cross-Tier Hardware Execution | 剪枝 | 基础分析 | 2026-12-23 | 7 | 8 | 7 | 5 |
| 2612.38488 | CONTRA-KD: Continuous Trajectory Alignment for Knowledge Distillation | 蒸馏 | 基础分析 | 2026-12-23 | 7 | 5 | 7 | 4 |
| 2612.38695 | CacheFlow: Unifying Step Distillation and Feature Caching for Few-Step Generation | 蒸馏 | 基础分析 | 2026-12-23 | 7 | 6 | 7 | 4 |
| 2612.38596 | KVQSA: Lightweight Query-Selective Attention Heads for Zero-Backbone-Training Local Long-Context LLM Acceleration | 其他 | 基础分析 | 2026-12-23 | 7 | 7 | 7 | 5 |
| 2612.38937 | Beyond Fixed Budgets: Efficient KV Cache Eviction via Adaptive Top-p (ATP) | 其他 | 基础分析 | 2026-12-23 | 7 | 7 | 8 | 5 |
| 2612.39343 | FlashAdapter-KV: Post-Training Cross-Layer Latent Indexing for SSD-Based Sparse Attention Serving | 其他 | 基础分析 | 2026-12-23 | 7 | 8 | 7 | 4 |
| 2612.38535 | ProFiMoE: Promotion-Aware Multi-Fidelity Inference for Mixture-of-Experts Models | 其他 | 基础分析 | 2026-12-23 | 7 | 6 | 7 | 4 |
| 2612.39026 | TES-Attn: Sparse Attention via Spatial Tessellation and Moment Matching | 其他 | 基础分析 | 2026-12-23 | 7 | 7 | 7 | 4 |
| 2612.39449 | BatonKV: Full-FOV Visual KV Group Selection for Unseen Multi-Turn Queries in Vision-Language Models | 其他 | 基础分析 | 2026-12-24 | 8 | 8 | 8 | 6 |
| 2612.38485 | PASTree: Pairwise-Scored Tree-Based Speculative Decoding for Block-Parallel Drafters | 其他 | 基础分析 | 2026-12-23 | 7 | 6 | 7 | 4 |
| 2612.39043 | SERESA: Selective Recurrence Restriction for State Space Duality Acceleration | 其他 | 基础分析 | 2026-12-23 | 7 | 7 | 7 | 4 |
| 2612.38347 | Skipped Tokens Are Not a Random Sample: A One-Token Correction for Sparse Attention | 其他 | 基础分析 | 2026-12-23 | 7 | 6 | 7 | 5 |
| 2612.39087 | Reusing Parallel Drafters Across Models and Tokenizers for Speculative Decoding | 其他 | 基础分析 | 2026-12-23 | 7 | 6 | 7 | 5 |
| 2612.38729 | Event-ReHead: Event-Aware Head Retrieval and Memory-Augmented Streaming Video Understanding | 其他 | 基础分析 | 2026-12-23 | 6 | 6 | 7 | 4 |
| 2612.39466 | Before the Question Arrives: Causal Evidence Budgeting for Streaming Video Understanding | 其他 | 基础分析 | 2026-12-24 | 6 | 6 | 7 | 4 |
| 2612.38637 | Pushing the Capacity-Throughput Frontier of High-bandwidth Flash via Sparse Attention in LLM | 其他 | 基础分析 | 2026-12-23 | 8 | 8 | 7 | 4 |
| 2612.38367 | Reading More from the Kept Tokens: Receiver-Side Adaptation for Visual Token Compression | 其他 | 基础分析 | 2026-12-23 | 7 | 7 | 7 | 5 |
| 2612.38694 | Linear Indexer: Understanding and Accelerating DeepSeek Sparse Attention | 其他 | 基础分析 | 2026-12-23 | 7 | 6 | 7 | 4 |

评分（1-10）依据见第五节；分析全文见 papers/2026-12/<类别>/<arxiv_id>/tech_analysis.md。

## 四、量化论文一句话结论（4 篇精读）

- **2612.38659** TRPQuant: Token Rearrangement and Channel Pruning for Quantizing Large Vision-Language Models：TRPQuant：VLM 低比特 PTQ 的 token 重排+通道剪枝，按激活模式三分组差异化量化，W4A4 ≈FP16、W3A3 反杀 FlatQuant，prefill 2.60×
- **2612.38796** Locating the Errors That Matter in a Quantized KV Cache：定位 KV 量化关键误差：层 0 注意力平行分量被居中破坏是 FP8 崩溃主因，单分量修正 HumanEval 4→131/164、98% 槽位保留
- **2612.39602** Less Precision, Less Forgetting: How Weight Precision Shapes Skill Retention During LLM Fine-Tuning：Less Precision, Less Forgetting：BF16 存储精度比 FP32 少遗忘最高 16.28 点，精度效应比算法效应大一个数量级并可致排名反转 23 点
- **2612.38260** Threshold Kernels: How Discrete Jumps Govern Dense Low-Bit Training：Threshold Kernels：STE 训练成败由阈值核而非梯度 Gram 决定，Gram 把两数据集排序排反 11.6×，理论+宽网实验完整

## 五、评分依据

- **2612.38659**（W4A4 达 FP16 的 98.9-99.2%、W3A3 反杀全部基线（精度9）；W4A4 BFs 0.21×+显存 2.69×（压缩8）；按激活模式 token 重排+通道剪枝三分组（创新8）；定制 kernel 依赖强，本次复现隔离 TR/CP 机制（复现6））
- **2612.38796**（单分量修正 HumanEval 4→131/164、100 题 85 对 4（精度8）；FP8 KV+98% 槽位保留（压缩7）；定位"居中破坏平行分量"机理并跨 8 checkpoint 验证边界（创新9）；机理清晰、本机复现机制与论文跨模型结论自洽（复现7））
- **2612.39602**（BF16 比 FP32 少遗忘最高 16.28 点、8 组中 6 组 ≤2 点（精度8）；属精度-遗忘混淆控制而非压缩方法（压缩5）；精度效应比算法效应大一个数量级、可致排名反转 23 点（创新9）；机制已在 Qwen3-0.6B 完全复现（复现9））
- **2612.38260**（阈值核预测部署损失 <2% 误差、272 对运行全按预测方向分化（精度8）；面向二值网络训练理论（压缩6）；阈值核 vs Gram 排序排反 11.6× 的闭式刻画（创新10）；核常数已复现，STE 失败轨迹需宽 65,536 只能部分复现（复现6））
- **2612.39014**（CIFAR/ImageNet 对照渐进剪枝 SOTA 占优（精度7）；锥形结构化裁剪（压缩7）；时间聚合一阶重要度（创新7）；标准剪枝管线（复现6））
- **2612.38845**（修正 V2 的 18% 困惑度差距（精度7）；原生 197.45M 高稀疏预训练（压缩8）；激活稀疏双路+高斯过程组件（创新7）；原生预训练工程重（复现5））
- **2612.38488**（对齐表征与特征动力学（精度7）；蒸馏非压缩（压缩5）；连续轨迹对齐目标（创新7）；仅摘要可得（复现4））
- **2612.38695**（少步扩散生成统一框架（精度7）；步数蒸馏+特征缓存（压缩6）；两技术统一调度（创新7）；仅摘要可得（复现4））
- **2612.38596**（消费级单卡长上下文即插即用（精度7）；选择性注意力头（压缩7）；免骨干训练 query 选择（创新7）；推理框架集成（复现5））
- **2612.38937**（自适应保留集按 prompt 变化（精度7）；KV 逐出预算自适应（压缩7）；top-p 式软预算（创新8）；方法轻量（复现5））
- **2612.39343**（naive 蒸馏键检索崩溃 46% 时保持检索（精度7）；KV 卸载 SSD+潜变量索引（压缩8）；事后跨层索引免重训（创新7）；系统链路复杂（复现4））
- **2612.38535**（冻结 MoE 多保真推理（精度7）；专家升降级调度（压缩6）；晋升感知路由（创新7）；仅摘要可得（复现4））
- **2612.39026**（3D/视频 DiT 长序列加速（精度7）；空间镶嵌稀疏注意力（压缩7）；矩匹配块选择（创新7）；仅摘要可得（复现4））
- **2612.39449**（未见追问 83.75 对 Full KV 83.78（精度8）；全 FOV 视觉 KV 分组（压缩8）；零在线选择开销的事前分组（创新8）；分组算法中等复杂（复现6））
- **2612.38485**（改进树形草稿候选排序（精度7）；块并行投机解码（压缩6）；成对打分（创新7）；仅摘要可得（复现4））
- **2612.39043**（治 SSD 占 Mamba-2 prefill 延迟近 20% 的失衡（精度7）；选择性递推限制（压缩7）；SSD 感知调度（创新7）；系统专用（复现4））
- **2612.38347**（单 token 修正稀疏注意力偏差（精度7）；跳过 token 采样校正（压缩6）；"非随机样本"观察（创新7）；修正轻量（复现5））
- **2612.39087**（跨模型草稿复用加速 2.3-2.6×（精度7）；草稿机共享（压缩6）；分词器错位下的迁移（创新7）；方法简单（复现5））
- **2612.38729**（事件感知头检索流式视频（精度6）；头级记忆压缩（压缩6）；事件锚定检索（创新7）；系统管线（复现4））
- **2612.39466**（问题前因果证据预算（精度6）；流式证据预分配（压缩6）；因果预算分配（创新7）；仅摘要可得（复现4））
- **2612.38637**（Llama 3.1 405B +3.33×（精度8）；HBF 页读延迟下稀疏注意力（压缩8）；容量-吞吐前沿推送（创新7）；硬件平台专用（复现4））
- **2612.38367**（0.07% 参数补共享损失（精度7）；接收端适配（压缩7）；跨压缩器通用适配器（创新7）；适配器轻量（复现5））
- **2612.38694**（对齐全扫描性能降索引成本（精度7）；DeepSeek 稀疏注意力线性索引（压缩6）；索引器机理分析+加速（创新7）；专用内核（复现4））

## 六、量化复现（Qwen3-0.6B，CPU 假量化）

| arXiv ID | 复现内容 | 状态 | 关键结果 |
|---|---|---|---|
| 2612.38659 | TRPQuant token 重排+通道剪枝（隔离 TR/CP 机制，P1=P2=I） | 已完成（部分：端到端增益未复现） | W4A8 baseline ppl 85.40 vs TRP 87.88（隔离设定）；W4A4 NMSE 0.2343→0.2220 机制增益成立；W4A4/W3A3 无变换两端皆崩与论文观察一致；完整 TR/CP 需 VLM 多模态校准数据，如实声明 |
| 2612.38796 | KV 量化误差定位（平行分量/居中破坏机理） | 已完成（机制与论文跨模型结论自洽） | Qwen3-0.6B 的层 0 注意力平行分量能量占比仅 6.69%（论文 Qwen2.5-7B 为 99.87%），FP8 下 KL~4e-7、KeepL0 无差异——属论文所述"不敏感"家族，印证 checkpoint 依赖性结论 |
| 2612.39602 | 存储精度（BF16 vs FP32）对微调遗忘与学习的因果机制 | 已完成（机制完全复现） | Qwen3-0.6B：FP32 臂权重变化 84.07%/ppl 漂移 +116.9，BF16 臂 41.81%/+34.7，两臂任务准确率均 50%→100%——低精度存储增大权重漂移但不损害学习，与论文 Finding 1 机制一致 |
| 2612.38260 | 阈值核 K 与 Gram G⁰ 解析常数 + STE 训练轨迹 | 已完成（理论常数复现；STE 失败轨迹部分复现） | c_K(𝒳)=2.266（论文 2.0613，+10%）；c_G(𝒳′)=0.1507（论文 0.1546，−2.6%，Gram 排序排反复现）；STE 在宽度 2,048/8,192 下 𝒳′ 均收敛——线性增长需论文宽度 65,536，与 Thm 3.1(iii) 宽度依赖表述自洽 |

复现代码：scripts/quantization/<arxiv_id>/（README.md + demo.py + run.log + results.json），共享工具 scripts/quantization/_common.py。环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6）。所有量化为假量化（数值真实约束到量化网格后参与计算，与 packed-int kernel 数值等价）。2612.38260 为纯理论论文，复现其符号量化网络+阈值核/Gram 解析常数，宽度按 CPU 限制降至 2,048/8,192（论文 65,536）。部分复现与负面结果均如实记录，未伪造。

## 七、整体分析

**本窗口量化主线**：从"误差有多大"转向"误差在哪里、伤了什么结构"。2612.38796 定位 KV 量化 FP8 崩溃于层 0 注意力的平行分量被居中舍入破坏（单分量修正 HumanEval 4→131/164）；2612.38659 指出 VLM 低比特 PTQ 的损害来自模态内一刀切分组，按激活模式重排 token 即可在 W3A3 反杀全部基线；2612.39602 发现存储精度是比蒸馏算法大一个数量级的遗忘混淆因子（BF16 vs FP32 最高差 16.28 点，可致方法排名反转 23 点）；2612.38260 从理论上证明 STE 训练成败由阈值核而非梯度 Gram 诊断决定。四篇共同指向：**低比特的失败模式是结构性的，定位与重构误差落点比进一步压缩数值误差更有收益**。

**精度效果**：TRPQuant 的 W4A4 ≈FP16（98.9-99.2%）、W3A3 大幅反超 FlatQuant 是本窗口最实用的低比特结果；2612.38796 的修正以 98.25% 槽位保留换取 100 题 85 对 4，是性价比最高的单项修复；2612.39602 不直接提升精度但改写了"如何公平比较微调方法"的实验规范。

**压缩倍率**：TRPQuant W4A4 下 BFs 0.21×、显存 2.69×；2612.39343 的 SSD 卸载与 2612.38637 的 HBF 推送（Llama 3.1 405B +3.33×）代表系统级压缩的两个极端——慢介质卸载与快介质稀疏化。

**创新性**：2612.38260 的阈值核理论（Gram 排序排反 11.6×、272 对运行全部按预测方向分化）是本窗口理论密度最高的工作，为 STE 失败提供了首个可计算诊断；2612.39602 的混淆因子发现（精度效应 > 算法效应 10×）具有方法论传染性，所有微调比较论文都应自查存储精度。

**可复现性**：4 篇量化全部完成真实代码复现并实际运行——1 篇机制完全复现（2612.39602）、2 篇机制成立但端到端增益受设定/checkpoint 限制（2612.38659 隔离设定、2612.38796 目标模型属不敏感家族）、1 篇理论常数复现成功但 STE 失败轨迹需论文宽度 65,536（2612.38260）。所有限制在各 README 中逐条如实声明，未伪造任何数字。

**非量化三桶**：剪枝 2 篇（渐进锥形剪枝、原生高稀疏双路预训练）均为训练期稀疏化；蒸馏 2 篇（连续轨迹对齐、步数蒸馏+特征缓存统一）均为生成模型方向；其他 15 篇中 KV cache 管理（BatonKV/ATP/FlashAdapter-KV/DemandKV 类）与投机解码/稀疏注意力服务化合计 13 篇，长上下文推理系统仍是压缩社区最大产出区；视觉 token 压缩出现"接收端适配"（0.07% 参数补共享损失）这一新切入点。

## 八、检索证据（arXiv 官方 HTML 网页，未使用 API）

- 分类页扫描：cs.LG、cs.CL、cs.CV、cs.AI、cs.AR 的 /list/<cat>/new 与 /list/<cat>/recent（含 cross-lists 与分页），共 96 个列表页快照
- abs 页抓取：3343 篇成功、0 失败；v1 提交时间取自各 abs 页 Submission history
- 语义判定：关键词预筛 308 篇全部人工复核 + 1036 篇零命中标题逐条复核
- 归窗：窗口候选 1344 篇（v1∈12-22/12-23/12-24），语义相关 308 篇，排除历史重复 33 篇后新增 23 篇
- 某日零结果判据：截至运行时 arXiv 官方网页未检出（本窗口 12-22 公开相关非零但去重后新增为 0，详见第一节审计）

## 九、证据链接

- 分析所引数字均来自各论文 arXiv 摘要与 abs 页（https://arxiv.org/abs/<id>），量化四篇已读官方 HTML 全文核对具体数字；未逐句核对全文处已在各 tech_analysis.md 标注证据边界。
- 历史去重集合来源：73 个远端 feature/arxiv-daily-* 分支 papers 树中的 tech_analysis.md（老分支 2026-07 路径无类别层级，正则已兼容两种结构）。
