# arXiv 模型压缩日报 2026-12-04（运行日 2026-12-05）

> 检索窗口：**2026-12-02 ~ 2026-12-04**（R-3、R-2、R-1，本地时区）｜ 数据源：arXiv 官方 HTML 分类页（不用官方 API）｜ 主日期 R-1 = 2026-12-04。
> 分支：`feature/arxiv-daily-2026-12-05`（基于 origin/main，独立快照）｜ 分析全文见 `papers/2026-12/<domain>/<id>/tech_analysis.md`。

## 一、去重审计

| 审计项 | 数值 |
|---|---|
| 扫描历史远端分支数 | **60**（全部 `origin/feature/arxiv-daily-*`，只读） |
| 历史已分析论文 ID 数 | **782**（从各分支 tech_analysis.md 规范化提取，metadata 交叉核验） |
| 窗口原始相关数（逐日） | 12-02：**46** ｜ 12-03：**26** ｜ 12-04：**0**（未公告，见下） |
| 窗口内历史重复（已分析） | **31**（全部来自昨日分支 `feature/arxiv-daily-2026-12-04`，v1=12-02） |
| **本次新增分析** | **41**（12-02 提交 15 篇 + 12-03 提交 26 篇） |

- 窗口候选池 53+4 篇抓 abs 页逐篇核验 v1 提交时间；出窗排除 6 篇（v1=11-26、11-27、12-01×4）。
- 31 篇历史重复的 abs 页 v1 已抽验（如 2612.04275 实际 v1=12-02，昨日记录 submitted=12-03 系口径差异，以 abs 页为准）。
- 与 782 历史 ID 程序化求交：**本次 41 篇与历史交集为空**（提交前重验通过）。

## 二、2026-12-04（R-1）零结果声明

**截至运行时（2026-12-05 00:10 CST）arXiv 官方网页未检出 2026-12-04 提交（v1）的模型压缩论文。**

原因与证据：arXiv 列表页按美东时间分组公告，组标签日 = v1 提交日 + 1（已用已知 ID 实证，如 2612.04275 v1=12-02 出现在 "Thu, 3 Dec" 组）。运行时 12-05 为周六，/list 的 new 列表停在 **Fri, 4 Dec**（v1=12-03）与 **Thu, 3 Dec**（v1=12-02）两组；v1=12-04 的论文尚未公告（预计进入 Mon, 7 Dec 组）。已完整扫描的分类页与覆盖证据：

| 分类页 | 覆盖组 | show 覆盖 |
|---|---|---|
| /list/cs.LG/new + recent | Fri 4 Dec + Thu 3 Dec | showing 285/285、728/728（全组） |
| /list/cs.CL/new + recent | 同上两组 | 全组条目 |
| /list/cs.CV/new + recent | 同上两组 | 全组条目 |
| /list/cs.AI/new + recent | 同上两组 | 全组条目 |
| /list/cs.AR/new + recent | 同上两组 | 全组条目 |

new submissions 与 cross-lists 均检查；窗口外相邻组（Wed, 2 Dec 组，v1=12-01）的可见条目作为阳性对照。后续运行（12-06/12-07）的三天窗口将自动回查 12-04。

## 三、新增论文总表（41 篇，按分类）

评分 1–10：精度（accuracy）｜压缩/效率（compression）｜创新（innovation）｜可复现（reproducibility）。

### quantization（2 篇，含 Qwen3-0.6B 复现）

| ID | 标题 | 提交 | 一句话结论 | 精 | 压 | 创 | 复 |
|---|---|---|---|---|---|---|---|
| 2612.04850 | CHALICE: Hardware-Legal Code and Scale Optimization for FP4 Quantization | 12-03 | MXFP4/NVFP4 下 codes+scales+全局乘子在冻结层输出二次目标下联合优化（乘子闭式解+耦合扫描达 ε-局部最优），10 个模型-格式块中 8 个 PPL 与最强基线差 ≤0.09，Qwen3.5-9B NVFP4 AIME25 最高 +2.6 | 8 | 9 | 9 | 7 |
| 2612.05140 | Fixed-Point Smoothing for Group-Wise Quantization | 12-03 | 组-wise 量化下逐通道独立 smoothing 是次优的：把最小化输出平方误差写成组内 scales 的不动点问题，免训练迭代联合精修，DiT 图像/视频生成质量一致改善 | 7 | 6 | 8 | 6 |

### pruning（10 篇）

| ID | 标题 | 提交 | 一句话结论 | 精 | 压 | 创 | 复 |
|---|---|---|---|---|---|---|---|
| 2612.05108 | JPT-Pruner: Joint Patch-Token Pruning for Vision-Language-Action Models | 12-03 | 用上一帧 LLM 注意力预测当前帧重要性，VE 前+LLM 前独立预算联合剪枝（免训练）；π0.5 上 token-only 省 51.73% FLOPs、SR 仅降 0.02pt | 8 | 8 | 8 | 8 |
| 2612.05158 | Semantic Token Ordering for Faithful Video Diffusion Acceleration | 12-03 | SemCurve 沿 1D 语义曲线（MST+seriation）重排 post-RoPE token，固定块天然内容连贯、不改 paged kernel；HunyuanVideo 1.69× 加速 36.90dB，比聚类基线 PSNR +0.48~1.76dB | 8 | 8 | 9 | 7 |
| 2612.05248 | CoTAC: Codec-Prior-Guided Token Triage and Compression for Streaming Video Understanding | 12-03 | 严格因果+免训练+即插即用：codec 编码代价定帧采样、运动矢量做 token 分诊、类型感知 KV 压缩；6K 预算下 TTFT −26.4%、显存 −8.3%，StreamingBench 81.96% | 8 | 8 | 8 | 7 |
| 2612.05432 | AnoPrune: Training-Free Normality-Guided Token Pruning for Industrial Anomaly QA | 12-03 | 用正常特征记忆库当外部参照系，只保留偏离最大的 13.4% token（记忆库不进输入）；Qwen2.5-VL-7B 提速 1.64× 且反超全输入，4 个 MLLM +2.4~4.8 分 | 9 | 8 | 8 | 7 |
| 2612.05634 | DriveSink: Visual Token Compression with Attention-Sink Compensation | 12-03 | 压缩=选择（相关性分数保留）+补偿（丢弃 token 汇总进 BOS sink）双分支解耦；10–25% token 下稳健，prefill 最高加速 3.19× | 7 | 8 | 7 | 8 |
| 2612.05684 | Punctum: Selective Token Extraction for AI-Generated Video Detection | 12-03 | 相邻帧局部匹配残差大处即生成伪影（1.4% token 反超全 token readout），上下文引导证据适配+真实参考评分 | 8 | 7 | 7 | 7 |
| 2612.05711 | Remove, Compensate, Fold or Factorize? Benchmarking FFN Neuron Pruning | 12-03 | 28 方法×6 模型受控基准：refit 把选择器差异减半（15.1→7.8），幅值选择 refit 后翻身；**宽度剪枝只在 CUDA graphs 下降 batch-1 延迟** | 7 | 5 | 8 | 9 |
| 2612.05940 | MosaicAttention: Dual-Pooled Sparse Attention for Multi-View 3D Geometry | 12-03 | 2D 平均+最大双池化做块路由（理论上分别保均值 logit/捕捉极值变化）+层敏感预算；128 视图 50% 稀疏 2.81× 加速 | 7 | 8 | 7 | 7 |
| 2612.06007 | DriveZip: Geometry- and Semantics-Guided Visual Token Compression | 12-03 | 代表 token 选择（actor/road+多样性）与 patch 分组（深度感知）联合优化，聚合权重在规划目标下学习；10% 保留率碰撞率最低，NAVSIM 87.55（+3.28） | 9 | 8 | 8 | 6 |
| 2612.06109 | RSPrune: Removal-Sensitivity-Guided Visual Token Pruning | 12-03 | 层-wise 组移除分析发现"移除敏感度"比文本-视觉相关性更可靠且跨层一致；中间层免训练剪枝 80% token，三数据集 41.6%→47.1%，加速 6.43× | 8 | 9 | 7 | 7 |

### knowledge_distillation（12 篇）

| ID | 标题 | 提交 | 一句话结论 | 精 | 压 | 创 | 复 |
|---|---|---|---|---|---|---|---|
| 2612.03006 | CrossDLM: Distilling Language Knowledge Across Generative Processes | 12-02 | 用教师序列级分数在后续文本上下文中评估候选 token，修复 AR→扩散 LM 的双向重建监督错位；每模型仅 ~0.10B rollout token 全面超 causal-prefix 蒸馏 | 8 | 7 | 9 | 7 |
| 2612.03511 | Mixtillation: Few-Step Pixel Generation from Many Teachers in Any Space | 12-02 | 多异构教师蒸馏=reward tilting（1 prior 定分布+judge 倾斜），分布冲突但 reward 可加；3B pixel prior+2 judge 超其 100 步教师 | 8 | 7 | 9 | 6 |
| 2612.03713 | DIAN-KD: Decoupling Input Difficulty from Target Reliability | 12-02 | 学生看困难视图、监督锚定教师干净视图，难度与可靠性解耦；增益严格单向（反向消融归零），CIFAR-100 7/9 设定最优 | 8 | 6 | 9 | 7 |
| 2612.03783 | MELD: Efficient Semantic-Aware Multi-Exposure Fusion via Large-Model Distillation | 12-02 | 大模型教师只做外观决策（投影到联合曝光网格重渲染监督），学生局部仿射保内容；三基准多数指标第一，1024 边 >100 FPS | 8 | 8 | 8 | 7 |
| 2612.03875 | SP-ViSD: Student-Paced Visual Curriculum for Self-Distillation | 12-02 | 学生 response attention 已隐式定位证据（无需区域标注），负参考视图按学生节奏从全遮罩逐步揭示；C(SD)² 修复 softmax 散度盲区 | 7 | 6 | 8 | 6 |
| 2612.04920 | Shifted in Training, Recovered at Inference: Recentering Thinking Models | 12-03 | OPSD 训练后学生存在每层与问题无关的残差流公共偏移，推理时逐层减去（免训练）即恢复退化精度、参考幻觉 −56~75%、重新考虑恢复 35~63% | 8 | 7 | 9 | 8 |
| 2612.05081 | Symbolic Knowledge Distillation for Auditable Credit Scoring (GXS Bank) | 12-03 | 高容量教师经符号回归蒸馏成 14 项可审计方程（AUC 0.769 vs 0.801），4 个月生产试点通过全部预设定检查——蒸馏即黑盒→白盒转换 | 7 | 9 | 6 | 5 |
| 2612.05142 | S-Finish: Recovering Quality in Few-Step Diffusion with Distilled Students | 12-03 | 少步扩散尾步缺陷定位：只换最后一步为 ODE 解（闭合 14–48% 差距）；用现成一步学生实现，免训练，盲评 85/87% 偏好 | 8 | 7 | 8 | 9 |
| 2612.05524 | AnyFlow 2.0: Large-Scale Video Diffusion Distillation with DTR | 12-03 | 轨迹+分布监督施加在**同一 on-policy 状态**的连续参数化轨迹上（DTR）+参数化 fake score；5.6B–33B 三模态数据无关蒸馏 SOTA | 8 | 7 | 8 | 5 |
| 2612.05725 | SensiDiff: Distilling Structured Text Comparison into Encoder Models | 12-03 | LLM 的 diff 式跨语言对比标注蒸馏到 encoder：两阶段训练（蒸馏+域内微调），最佳 encoder 达教师 86–96% | 7 | 7 | 6 | 7 |
| 2612.06138 | RAPID: How to distill models in-domain (fast) | 12-03 | 渐进分辨率+token dropping+多层特征蒸馏三件套，5× 更少算力超 ImageNet 蒸馏 SOTA；7k–197k 样本从头蒸馏 ViT-S 接近 DINOv2-B | 8 | 8 | 8 | 8 |
| 2612.06298 | DDMD-V: Distilling Uniform Discrete Diffusion into One-Step Video | 12-03 | 首个均匀离散扩散视频一步蒸馏：on-policy 中间状态沿教师腐化路径+FSQ 空间时空对抗正则；49 帧 33,280 token 一次前向，VBench 82.25 反超 50 步教师，>50 fps | 9 | 9 | 9 | 6 |

### other（17 篇：架构/缓存/系统/理论等）

| ID | 标题 | 提交 | 一句话结论 | 精 | 压 | 创 | 复 |
|---|---|---|---|---|---|---|---|
| 2612.03102 | BiLoopFormer: Reusing a Shared Transformer Stack Forward and Backward | 12-02 | 反转 token 序因注意力置换等变而无效，掩码才是真对称破缺：prefix/suffix 双 mask 双向复用同一栈，等 FLOPs 参数 3.6× 少于 ViT | 7 | 9 | 8 | 7 |
| 2612.03240 | Policy Forcing: Learning KV Cache Masking Policy for AR Video Generation | 12-02 | cache masking 形式化为 MDP（反事实比较解 entry 效用耦合），学轻量策略逐步 mask；分钟级视频一致性提升，策略零重训跨生成器迁移 | 8 | 7 | 9 | 5 |
| 2612.03313 | FreQUNet: Lightweight 3D Medical Segmentation via Frequency Inductive Biases | 12-02 | ~1M 参数 3D U-Net 靠小波频率操作（无损 stem/保信息下采样/decoder 引导跳跃）追平参数多 100× 的 SOTA，大小数据集均验证非小数据伪影 | 9 | 9 | 8 | 8 |
| 2612.03469 | DLS3D: Efficient Multi-View 3D Perception by Dynamic Layer Selection | 12-02 | 层间冗余分析→相似度感知动态层选择（推理只激活任务相关层）：检测参数 −34~42%、延迟 −19~22%，与 token 选择持平 | 8 | 8 | 7 | 8 |
| 2612.03522 | SnapAct: Efficient Visual-Action Memory for Long-Horizon VLA | 12-02 | 快照视觉锚点+自监督动作 token（重构目标免标注、可解码回动作）：算力 −12.8×、存储 −49×，记忆同时记"看到+做过" | 8 | 9 | 8 | 6 |
| 2612.03809 | Value Locality in Specialized Vision Transformers (S=ViTs) | 12-02 | 专用任务下 ViT 注意力块存在强值局部性，可直接构造免训练结构压缩（不改权重），保精度同时显著提效 | 6 | 7 | 8 | 4 |
| 2612.03825 | Fovea3D: Where to Spend Scene Tokens in 3D LMMs | 12-02 | 指令条件 scene tokenizer（中央凹视觉）：相关性引导沿 Hilbert 曲线合并 superpoint，固定预算下指令相关区保细节，预算越紧优势越大 | 8 | 8 | 8 | 6 |
| 2612.03856 | AutoCache: Agent-Designed Caching for Image/Video Generation | 12-02 | LLM 搜索 agent 自动发现扩散缓存策略（信号+决策规则），搜索期用 LLM、部署期零调用；三模型一条策略各获 1.99–3.14× 加速且保真度更优 | 8 | 8 | 8 | 6 |
| 2612.04174 | CodecMem: Fast Adaptive Visual Memory for Video/World Models | 12-02 | 首个生成式视频模型的运动补偿 tubelet codec：warp 失败处才存残差；60s 上下文基准 12 基线第一、FLOPs −18×，超出训练长度仍优 | 9 | 9 | 9 | 6 |
| 2612.04455 | Noise Is Cheap, Truncation Is Not: Retraining-Free Compression of a Clinical Triage Model | 12-02 | 10 配置×非劣效规则（paired bootstrap 三指标联合 <0.05）：INT4 噪声通过而 64-token 截断败——扰动信息比删除信息便宜；延迟 2.0–3.9×、能耗 2.9–6.0×（实测） | 8 | 7 | 9 | 7 |
| 2612.04818 | Hybrid-Recast: Converting Qwen3 to a GQA-Mamba2 Hybrid | 12-03 | Qwen3-8B 36 层中 17 层换 Mamba2，15B token（预训练量 0.042%）恢复 97.5%+；cache −35%/−45.7%（1k/8k），蒸馏通信优化单步 394.8s→9.3s | 8 | 8 | 9 | 7 |
| 2612.04959 | What to Cache for Consistent AR Video Generation (SedimentKV) | 12-03 | middle KV 的注意力广泛分布（非少数锚帧）且缓存误差向后传播——相似度选择会强化累计漂移；SedimentKV 广泛覆盖+偏早期参考，240s 评测一致性一致改善 | 8 | 7 | 8 | 6 |
| 2612.04985 | A Survey of LLM Quantization: Representation/Optimization/System | 12-03 | 三视角（表示/优化/系统）统一框架重构 LLM 量化设计空间，每个方法=三视角设计选择组合，形成可比较的设计定律 | 7 | 7 | 8 | 9 |
| 2612.05351 | PTMO: Enable Neural Network for Elastic Matryoshka Inference at Low-Cost | 12-03 | 免训练弹性宽度推理：识别函数保持变换组（MPIG，置换/正交自由度），重要度变换+分组显著性对齐，现成模型直接嵌套化 | 7 | 7 | 8 | 5 |
| 2612.05557 | Trading Width for Depth: Exact and Approximate Serialization | 12-03 | 浅宽→深窄网络的函数保持变换构造：ReLU 下全空间精确，宽度 ⌈N/L⌉+2d+2K，扩展至卷积——深度-宽度的显式兑换公式 | 6 | 5 | 9 | 8 |
| 2612.06316 | LoopDrive: Compact End-to-End Driving with Looped Transformers | 12-03 | 驾驶三模块分别引入循环的系统消融：感知与轨迹生成有效（省参数省算力保性能），轨迹评分无效——模块级压缩敏感性范式 | 6 | 7 | 7 | 5 |
| 2612.06318 | LiteCa: Memory-Efficient Feature Caching for Diffusion | 12-03 | AdaLN 调制参数低秩→缓存低秩表示替代模块特征（可调秩），缓存显存 −90~99%，Test-Time Correction 不改 forecasting 即提质 | 8 | 9 | 8 | 7 |

## 四、量化复现（Qwen3-0.6B）

| 论文 | 位置 | 验证结果 |
|---|---|---|
| 2612.04850 CHALICE | `scripts/quantization/2612.04850/` | 真实 Qwen3-0.6B 权重+校准激活；CHALICE 耦合扫描在 **11/12**（格式×层）组合上输出误差优于 RTN（MXFP4 6/6、NVFP4 5/6），典型改善 1–3%，扫描收敛即 ε-局部最优的体现；E4M3 细粒度 scale 使 NVFP4 普遍优于 MXFP4（硬件表示论点的佐证）。FP4 全模型端到端对 0.6B 不可用（论文实验在 8B+），已在 README 声明边界 |
| 2612.05140 不动点平滑 | `scripts/quantization/2612.05140/` | W8A8（per-token×group128）下不动点精修一致不劣于 SmoothQuant 几何式，L0（outlier 最显著层）改善 5.2%，平均 1.6%；8-bit 误差下限（<1%）限制了幅度——论文的强耦合效应在 ≤4bit 场景 |

两个 demo 均在本机 CPU 实跑通过（`/usr/bin/python3`，torch 2.8；Qwen3-0.6B 已缓存离线加载）。

## 五、整体观察

1. **本窗口量化论文仅 2 篇**（周四/周五公告档的量化产出低于周一~周三），但质量高：CHALICE 把 FP4 推进到"可部署配置联合优化+最优性证书"，不动点平滑给组-wise 量化一个统一求解语言。配套的量化综述（2612.04985）三视角框架值得作为后续分析模板。
2. **token 剪枝/压缩是绝对热点**（10 篇 pruning + other 中 6 篇以上）：驾驶（DriveSink/DriveZip）、遥感（RSPrune）、工业（AnoPrune）、流式视频（CoTAC）、生成检测（Punctum）垂直场景全面开花；共同趋势是"任务相关先验+补偿机制"（sink 补偿、记忆库参照系、codec 先验）。
3. **缓存机制研究成熟**：运动补偿 codec（CodecMem）、AdaLN 低秩（LiteCa）、策略搜索（AutoCache）、middle KV 机制（SedimentKV）、MDP 策略（Policy Forcing）五条路线并存，"缓存什么/何时缓存/如何补偿"的设计空间正在收敛。
4. **蒸馏侧的两个"反直觉"结果**：剪枝后精度反升（RSPrune 41.6→47.1、NeuroNCAP 反超）与一步学生反超多步教师（DDMD-V VBench 82.25 vs 81.75）——压缩的正则化效应值得系统性研究。
5. **评测方法论在进步**：FFN 剪枝基准（refit 把方法差异减半）、临床非劣效规则（paired bootstrap 联合边际）两个工作提示：压缩社区正在从"比数字"转向"受控比较+不确定性量化"。

## 六、产物清单

- 41 篇精读：`papers/2026-12/{quantization,pruning,knowledge_distillation,other}/<id>/tech_analysis.md`
- 量化复现：`scripts/quantization/{2612.04850,2612.05140}/`（README.md + demo.py，共享工具 `_common/qd_utils.py`）
- 元数据：`metadata/2026-12/papers_index.json`（含 query_window、dedup_source_branches、historical_analyzed_ids_count=782、excluded_duplicate_ids=31、raw_relevant_per_day、new_papers_count=41）、`keywords.csv`
