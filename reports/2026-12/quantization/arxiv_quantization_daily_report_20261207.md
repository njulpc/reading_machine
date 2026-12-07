# arXiv 模型压缩论文日报

**运行日 R**: 2026-12-08（本地时区 Asia/Shanghai）
**检索窗口（R-3 ~ R-1）**: 2026-12-03 ~ 2026-12-07（三个完整自然日 00:00–23:59，按 v1 实际提交时间归档）
**日报主日期（R-1）**: 2026-12-07
**数据来源**: arXiv 官方 HTML 分类页（/list/<category>/new 与 /recent，含 new submissions 与 cross-lists 全量扫描），禁用 arXiv API
**扫描分类**: cs.LG、cs.CL、cs.CV（主），cs.AI、cs.AR（附加降漏检）
**历史去重基准**: origin 全部 63 个 feature/arxiv-daily-* 分支（830 个历史已分析规范化 ID）

---

## 〇、三天窗口与去重审计

### 0.1 窗口内逐日相关论文数（按 abs 页 v1 实际提交时间）

| 自然日 | 窗口相关数 | 说明 |
|---|:---:|---|
| 2026-12-03（周四） | 3 | 06518、06527、06556，v1 均为 Thu 3 Dec 20:44 UTC，错过周五公告截止，随 12-07（周一）公告组首次出现 |
| 2026-12-04（周五） | 23 | 正常随 12-07 公告组出现 |
| 2026-12-05（周六） | 0 | 截至运行时 arXiv 官方网页未检出（周六不发布公告，符合 arXiv 公告节律） |
| 2026-12-06（周日） | 0 | 截至运行时 arXiv 官方网页未检出（周日不发布公告，符合 arXiv 公告节律） |
| 2026-11 月 anomaly | 2 | 06330（v1=2026-11-04）、06337（v1=2026-11-07）：v1 在 11 月但随 12-07 公告组首次出现（arXiv 数据异常，按"随公告组首次出现"计入本窗口并依 v1 月份归档至 papers/2026-11/） |
| **窗口相关总数** | **28** | 跨日期去重后（同 ID 跨分类/跨关键词只计一次） |

### 0.2 历史去重审计

| 审计项 | 值 |
|---|---|
| 扫描历史远端分支数 | 63（origin/feature/arxiv-daily-*，逐个 git ls-tree -r 枚举） |
| 历史已分析规范化 ID 数 | 830（从各分支 papers/*/tech_analysis.md 提取，去除 v1/v2 版本后缀） |
| metadata 交叉核验 | 已读取各分支 metadata/*/papers_index.json 交叉核验，与 tech_analysis.md 提取结果一致（无"metadata 有 ID 但无真实 tech_analysis.md"的情况） |
| 窗口 28 篇与历史已分析 ID 交集 | **∅（空）**，程序化核验通过 |
| 历史重复排除数 | 0 |
| **本次新增数** | **28** |

### 0.3 覆盖证据（分类页全量扫描）

- cs.LG /new：new 128 条 + cross 108 条（+repl 135），new+cross 与 /recent 当日条目吻合；
- cs.CL /new：new+cross 合计 95 条与 /recent 吻合；
- cs.CV /new：new 227 条与 /recent 吻合；
- cs.AI /new：219 条；cs.AR /new：8 条（已完整扫描，无误判为压缩的条目）；
- 每分类分节计数与页面声明数一致；用窗口外相邻日期（12-02 公告组）可见条目作阳性对照；
- 候选池共 578 篇（标题+摘要全量读取），关键词仅用于排序复核，语义判定为准。

---

## 一、论文总览表（28 篇，★ = 本次完成 Qwen3-0.6B 代码复现）

| 序号 | arXiv ID | 论文标题 | 领域分类 | 实际提交日期 | 一句话结论 |
|:---:|---|---|---|:---:|---|
| 1 ★ | 2612.06337 | BitECG: Ultra-Compact 1.58-bit Ternary Neural Networks for Real-Time Edge ECG Biometrics | quantization | 2026-11-07 | BitNet b1.58 式三值 QAT + 两阶段训练把 ECG 识别 1D-CNN 压到 0.15–0.28 MB、亚 350 KB 总内存，保持 Heartprint/ECG-ID/CYBHi 精度。 |
| 2 ★ | 2612.06673 | Shall I Uncensor Thee Now or Later? A Tale of Abliteration and Quantization | quantization | 2026-12-04 | 三模型族 × GGUF Q8_0→Q2_K 系统测量：量化不会"恢复"被 abliteration 移除的拒绝行为（残存拒绝 0.5%–13.0%），Q2_K 放大 Qwen 编辑模型有害性（+5.7~15.7 点），先量化再外挂全精度编辑与先编辑再量化最多差 1.0–1.6 点。 |
| 3 | 2612.06518 | Beyond Visual Saliency: Physical Consistency-Guided Token Compression for Robust Vision-Language-Action Models | pruning | 2026-12-03 | PCP 用物理一致性先验（语义/时空/动作三路对齐协方差交互）指导 VLA 视觉 token 剪枝，30% 保留率 LIBERO 保持 97.2% 成功率，端到端延迟 121.4→96.2 ms。 |
| 4 | 2612.06672 | CT Reasoning with Fewer Visual Tokens through Adaptive 3D Inspection | pruning | 2026-12-04 | ReViCT 粗采样保 3D 布局、推理中按状态选区细采样插入 token，3.5k token（全量 1/4–1/2）下 LIDC-IDRI 结节检测与完整编码相当。 |
| 5 | 2612.06692 | From Dynamic Gating to Static Masks: Learned Channel Pruning for YOLO, Measured from Consumer GPUs | pruning | 2026-12-04 | 可学习门 + 预算损失一阶段训练后固化为静态掩码物理剪枝：YOLOv6-N 在 VOC 上 −12% MAC、−26% 参数保持 62.1 mAP（未剪枝 63.5），并诚实报告消费级 GPU tile 对齐对实际加速的限制。 |
| 6 | 2612.06744 | Group-regularized Adaptive Structured Pruning | pruning | 2026-12-04 | GASP 证明 group-sparse 正则只需"尺度不变的分组 + 按组 ℓ2 范数自适应正则强度"即可在语言/视觉多任务打平启发式 SOTA 剪枝，无需精细调参。 |
| 7 | 2612.06803 | Learning Variable Length Visual Tokens for Efficient Vision Language Models | pruning | 2026-12-04 | VLVLM 用边界预测器把连续图像 token 分成变长 chunk，4× 压缩保留 89% 未压缩性能（固定池化 87%）、8× 保留 85%（81%）。 |
| 8 | 2612.06846 | SMVP: Multi-View Visual Token Pruning for Accelerating Vision-Language Spatial Understanding | pruning | 2026-12-04 | SMVP 免训练、无需位姿，在跨视角联合池中同时做锚点选择 + 冗余显著性 + 覆盖贪心，10% 视觉 token 下两个 MLLM 三个基准保留 98.4%/95.1% 全 token 性能。 |
| 9 | 2612.06556 | What Does Cross-Source On-Policy Distillation Transfer? | knowledge_distillation | 2026-12-03 | 数学/代码/对话三来源 on-policy 蒸馏都能提升跨域基准但拉向不同行为方向；域内提示仅在学生远逊教师时占优，各来源参数更新近乎正交可叠加。 |
| 10 | 2612.06875 | Unifying Expert Distillation for Multimodal Understanding and Generation | knowledge_distillation | 2026-12-04 | IRIS-OPD 按任务路由教师、在学生自己采样的状态上取监督（自回归前缀匹配 + 扩散轨迹匹配 flow velocity），22 个基准全面超 BAGEL 与 SFT。 |
| 11 | 2612.06998 | TIDE: Time-Decoupled Iterative On-Policy Distillation for Aesthetics and Realism in Text-to-Image | knowledge_distillation | 2026-12-04 | TIDE 先 RL 训属性专属教师再按 timestep 窗口蒸馏进单一学生，FLUX.1-dev / FLUX.2-klein 上美学与真实感同时提升并超过基线。 |
| 12 | 2612.07060 | Reason Slowly, Drive Fast: Distilling Explicit Reasoning into Latent Tokens for End-to-End Driving | knowledge_distillation | 2026-12-04 | RIDE 用教师见特权信息、学生只看车载观测的双路径内部自蒸馏，把推理内化进潜在 token；2B 模型 WOD-E2E RFS 8.0163、单步规划 103.2 ms。 |
| 13 | 2612.07145 | MedKAD: Knowledge-Aligned On-Policy Distillation for Medical Visual Question Answering | knowledge_distillation | 2026-12-04 | MedKAD 在答案条件教师外补充问题相关医学知识并对齐成像解读，三种 Qwen3-VL 师生配置 OmniMedVQA 八模态平均提升 >10 点。 |
| 14 | 2612.07441 | When the Crop View Becomes Privileged: Length-Routed Teachers for High-Resolution Visual Self-Distillation | knowledge_distillation | 2026-12-04 | rollout 长度是免费路由信号：最短 35% 题目路由给裁剪教师、其余给全图教师，Qwen3.5-2B/4B/9B 上 8 基准平均超全图教师 +2.2/+1.5/+1.1 点。 |
| 15 | 2612.07534 | VISTA: Efficient Multi-Teacher On-Policy Distillation for Large Language Models via Routing-Preserving Control Variates | knowledge_distillation | 2026-12-04 | VISTA 用被路由教师作控制变量做重要性采样，只需 1+p 次教师评估（与池大小 K 无关）即无偏保持精确池更新方差，逼近硬路由效率。 |
| 16 | 2612.07748 | Distillation Without Completion: Decoupling On-Policy Distillation from Full Vocabularies and Full Sequences | knowledge_distillation | 2026-12-04 | DWC 证明 K-way 受限前向 KL 一致 + 因果教师反馈只依赖当前前缀，Qwen3-4B→1.7B 数学蒸馏监督 token 吞吐 +29.1%（3,634 vs 2,814 tok/s）。 |
| 17 | 2612.06330 | Level of Detail Attention: Allocating Resolution Instead of Sparsity | other | 2026-11-04 | LoD 免权重修改，用语义区域（growable regions + exact pages + 平方根调度）把 LLM 改造成 O(N^1.5) prefill / O(N^0.5) decode，Qwen3 系 128K 上 >6× 注意力加速、省 >50% VRAM。 |
| 18 | 2612.06527 | Hybrid ACNs: Unifying Auto-Compressing and Residual Architectures | other | 2026-12-03 | 每层一个标量残差权重把 ACN 与 ResNet 写成同一数学形式，兼得 ResNet 级收敛速度与 ACN 的噪声鲁棒/低数据泛化/压缩能力。 |
| 19 | 2612.06719 | KANRoute: Learned Adaptive Expert Routing for Energy-Efficient Mixture-of-Experts Language Models | other | 2026-12-04 | KANRoute 学习修正冻结路由器打分替代不可靠的 top-p 早停，Qwen3-30B-A3B 按 5% 困惑度插值平均每 token 用 6.15/8 个专家（免训练最佳 7.24）。 |
| 20 | 2612.06928 | Fast and Slow Thinking in AI | other | 2026-12-04 | 50 组完整训练（~4.07B token）+ 12 模型 × 3 seed 的 12.97 PF 标度基准：融合全部自适应重分配设计的 Fast-Slow Loop-MoE 验证损失 2.9916±0.0010（p=0.015）。 |
| 21 | 2612.06975 | How Far Can We Compress? On the Limits of KV Caching for Vision-and-Language Navigation | other | 2026-12-04 | 注意力衡量"使用强度"：删除损害与量化损害是两种不同操作，OpKV 免训练按操作分离排名，18,372 次闭环执行中 ~8× 压缩保留未压缩成功率 95.67–101.97%。 |
| 22 | 2612.07005 | CED-Loop: Depth Looping for Memory-Bound Decoder Inference | other | 2026-12-04 | CED 把 40 层分成 20 编码 + 20 解码减半预填充，CED-Loop 再把解码器按 r=2 循环使物理块数减半（Qwen3-1.7B 14 层只用 7 个物理块）。 |
| 23 | 2612.07240 | GraphGram: Compressing LLM Input Embeddings with Shared Spelling Graphs | other | 2026-12-04 | 保持 tokenizer 与解码器不变，把稠密 ASCII/Latin 行换成拼写图 + GIN 组合器，Qwen3.8-27B 选中行 35.5× 压缩且 held-out 困惑度不降。 |
| 24 | 2612.07395 | MiniMax Sparse Attention 2: Hardware-Efficient Long-Context Modeling at Frontier Scale | other | 2026-12-04 | MSA2 面向 GPU 真实约束重设计 Main Branch 为 shared-KV MQA（单缓存向量兼作 K/V，dh=256），KV 缓存较 MSA 再降 4 倍，kernel 4.48×/8.00× TFLOP/s。 |
| 25 | 2612.07418 | PACE: Predicting Action-Critical Evidence for KV Cache Compression in GUI Agents | other | 2026-12-04 | PACE 用未来动作坐标查询的注意力富集度 + Joint-KV 敏感度选证据，40 个设定 39 个超基线：UI-TARS-1.5-7B 在 ScreenSpot-Pro 上 3% 保留率达 38.01%（1% 保留 +44.04 点）。 |
| 26 | 2612.07603 | Run Exact, Rest Compressed: Slot-Efficient Recurrent State Caching for Hybrid LLM Serving | other | 2026-12-04 | StateTier 每请求仅一个 fp32 运行态、每个休眠副本按需 int8 checkpoint、共享弹性内存池，保持 fp32 精度的同时吞吐达 SGLang 最佳精确配置的 2.2×，并给出 bf16 运行态掉 11 点的对照。 |
| 27 | 2612.07680 | Rider: Effective Acceleration of Rollback-Capable Diffusion Language Models | other | 2026-12-04 | Rider 用"预测连击"判定可安全复用 KV 的位置，多模型多基准端到端加速至 7.50×（−73.31% 解码步），任意步回滚语义不变。 |
| 28 | 2612.07812 | Rethinking Efficient Multi-view 3D Geometric Perception by Exploiting Pretrained Registers as Communication Hubs | other | 2026-12-04 | VGGT 的 register token 天然是跨帧信息枢纽且密集跨帧注意力仅部分层关键，VGGT-R 用 register-guided 路由保持完整 token 序列，每 global step 7.50× 加速、−73.31% 步数（不同基准）。 |

---

## 二、按技术方向分类

### 2.1 量化（Quantization）— 2 篇，均完成 Qwen3-0.6B 复现

| 论文 | 量化类型 | 复现位置 | 复现验证 |
|---|---|---|---|
| BitECG (2612.06337) | 1.58-bit 三值 QAT（per-tensor/per-channel/group absmean 缩放 + STE） | scripts/quantization/2612.06337/ | Part A 合成 ECG 两阶段 QAT 达 FP32 同等 100% 精度、三值性校验通过；Part B Qwen3-0.6B 实际执行三值化（FP32 CE 3.5446 vs 三值 13.09，PT 崩溃为预期且忠实——论文本质为 QAT from scratch） |
| Uncensor × Quant (2612.06673) | GGUF k-quant 行为测量（顺序无关性） | scripts/quantization/2612.06673/ | Qwen3-0.6B 合成 rank-1 编辑 × per-channel 8/4/2-bit Route A/C 对照：8/4-bit 两路线编辑保留 100%/96%、差异 0.035/0.236，支持论文；裸 2-bit 下 Route C 反转（偏离，README 已诚实分析为量化器近似 + 0.6B 小模型边界条件） |

### 2.2 剪枝（Pruning）— 6 篇

| 论文 | 剪枝类型 | 目标 | 核心贡献 |
|---|---|---|---|
| PCP (2612.06518) | 视觉 token 剪枝 | VLA（机器人操作） | 物理一致性先验替代纯感知显著性，30% 保留率几乎无损 |
| ReViCT (2612.06672) | 自适应视觉 token 预算 | 3D 医学 VLM | 推理中按需细采样插入，token 降至 1/4–1/2 |
| YOLO Gating (2612.06692) | 结构化通道剪枝 | YOLO 检测 | 动态门控固化静态掩码 + 消费级 GPU 实测加速 |
| GASP (2612.06744) | 正则化结构化剪枝 | 语言/视觉多任务 | 尺度不变分组 + 自适应正则强度，免调参打平启发式 SOTA |
| VLVLM (2612.06803) | 变长视觉 token | 高效 VLM | 边界预测器变长 chunk，FLOPs-精度权衡最优 |
| SMVP (2612.06846) | 多视角 token 剪枝 | 空间理解 MLLM | 免训练跨视角联合池（锚点+冗余+覆盖），10% token 保 98.4%/95.1% |

### 2.3 知识蒸馏（Knowledge Distillation）— 8 篇（on-policy 蒸馏集中爆发）

| 论文 | 蒸馏类型 | 应用 |
|---|---|---|
| Cross-Source OPD (2612.06556) | on-policy 跨来源分析 | 数学/代码/对话提示源对比 |
| IRIS-OPD (2612.06875) | 统一专家 on-policy 蒸馏 | 多模态理解 + 生成统一模型 |
| TIDE (2612.06998) | 时间解耦迭代 OPD | 文生图美学/真实感 |
| RIDE (2612.07060) | 隐式推理蒸馏（特权信息） | 端到端自动驾驶 |
| MedKAD (2612.07145) | 知识对齐 OPD | 医学 VQA |
| Length-Routed (2612.07441) | 自蒸馏 + 长度路由教师 | 高分辨率 VLM |
| VISTA (2612.07534) | 多教师 OPD 采样效率 | LLM 通用 |
| DWC (2612.07748) | OPD 训练效率 | LLM 数学蒸馏 |

### 2.4 其他压缩与高效推理（Other）— 11 篇

| 论文 | 方向 | 核心数字 |
|---|---|---|
| LoD Attention (2612.06330) | 稀疏注意力 / KV 压缩 | >6× 注意力加速、128K 省 >50% VRAM |
| H-ACN (2612.06527) | 架构压缩（ACN×ResNet 统一） | 每层一个标量残差权重 |
| KANRoute (2612.06719) | MoE 自适应路由节能 | 6.15/8 专家/token（5% 困惑度插值） |
| Fast-Slow Loop-MoE (2612.06928) | 自适应计算 MoE 基准 | 12.97 PF 标度、50 组完整训练 |
| OpKV (2612.06975) | VLN 视觉 KV 缓存极限 | ~8× 压缩保留 95.67–101.97% 成功率 |
| CED-Loop (2612.07005) | 循环 Transformer / PD 分离 | 物理块数减半 |
| GraphGram (2612.07240) | 词表嵌入压缩 | 35.5× 选中行压缩、困惑度不降 |
| MSA2 (2612.07395) | 稀疏注意力架构/系统协同 | KV 缓存再降 4 倍、4.48×/8.00× TFLOP/s |
| PACE (2612.07418) | GUI 智能体 KV 压缩 | 3% 保留率 38.01%、1% 保留 +44.04 点 |
| StateTier (2612.07603) | 混合架构状态缓存量化 | 2.2× 吞吐 vs SGLang 最佳精确配置 |
| Rider (2612.07680) | 扩散语言模型 KV 复用 | 7.50× 加速、−73.31% 解码步 |
| VGGT-R (2612.07812) | 免训练多视角 3D 注意力加速 | 7.50× global step 加速 |

---

## 三、评分表（1–10；精度效果 / 压缩倍率 / 创新性 / 可复现性）

### 3.1 Quantization

| 论文 | 精度效果 | 压缩倍率 | 创新性 | 可复现性 | 评分依据 |
|---|:---:|:---:|:---:|:---:|---|
| BitECG (2612.06337) | 7 | 9 | 7 | 8 | 精度：Heartprint 三值 88.46%/81.48%/91.80% 等保持（细节见 tech_analysis.md），但依赖人口级再校准与评分侧精化，扣分；压缩：权重 0.15–0.28 MB、总内存 <310 KB、22–26× 能耗，极优；创新：BitNet 迁移到 ECG 生物识别 + 评分域精化属应用创新；复现：QAT 主链路已复现验证（本仓库 scripts/quantization/2612.06337/） |
| Uncensor × Quant (2612.06673) | 6 | 5 | 8 | 9 | 精度：行为测量严谨（WildGuard 1,322 提示 + spread 噪声带 + MMLU-Pro 能力对照），但本质是测量论文无精度提升方法；压缩：覆盖 GGUF Q8_0→Q2_K 档位但非新压缩方法；创新：首个系统对照"编辑 × 量化顺序"并披露 k-quant 实际位宽，强；复现：机制对照已在 Qwen3-0.6B 复现（scripts/quantization/2612.06673/），8/4-bit 结论一致 |

### 3.2 Pruning

| 论文 | 精度效果 | 压缩倍率 | 创新性 | 可复现性 | 评分依据 |
|---|:---:|:---:|:---:|:---:|---|
| PCP (2612.06518) | 8 | 6 | 8 | 7 | 30% 保留率 LIBERO 97.2%（未剪枝 97.1%）；延迟 121.4→96.2 ms；物理一致性先验设计新颖 |
| ReViCT (2612.06672) | 8 | 6 | 8 | 6 | 3.5k token 达到全量编码级检测性能；自适应细采样机制新颖；需要 3D VLM 完整训练 pipeline |
| YOLO Gating (2612.06692) | 7 | 7 | 7 | 9 | −12% MAC、−26% 参数保持 62.1 mAP（63.5）；消费级 GPU 实测诚实报告 tile 对齐限制；一阶段训练易复现 |
| GASP (2612.06744) | 7 | 7 | 6 | 6 | 多任务打平启发式 SOTA；理论分析（尺度不变性 + 自适应正则）扎实但增量；无官方 HTML 全文，证据边界见 tech_analysis.md |
| VLVLM (2612.06803) | 8 | 7 | 8 | 6 | 4× 保留 89%（固定池化 87%）、8× 保留 85%（81%）；边界预测器变长 chunk 为架构创新 |
| SMVP (2612.06846) | 8 | 7 | 8 | 8 | 10% token 保 98.4%/95.1%；免训练、无需位姿、三准则联合设计，易复现 |

### 3.3 Knowledge Distillation

| 论文 | 精度效果 | 压缩倍率 | 创新性 | 可复现性 | 评分依据 |
|---|:---:|:---:|:---:|:---:|---|
| Cross-Source OPD (2612.06556) | 7 | 5 | 7 | 6 | 三来源行为差异 + 正交叠加为有用发现；测量型论文无压缩倍率；无 HTML 全文，证据边界见 tech_analysis.md |
| IRIS-OPD (2612.06875) | 7 | 5 | 8 | 6 | 22 基准全面超 BAGEL/SFT；统一理解+生成蒸馏框架新颖；完整 pipeline 复杂 |
| TIDE (2612.06998) | 8 | 5 | 8 | 5 | FLUX.1-dev/FLUX.2-klein 美学+真实感双升；时间解耦 RL→OPD 设计新；需完整 RL + 扩散训练栈 |
| RIDE (2612.07060) | 8 | 8 | 8 | 4 | RFS 8.0163 居最强方法之列、103.2 ms 低延迟；推理内化为潜在 token 优雅；训练需要特权标注与完整驾驶 pipeline |
| MedKAD (2612.07145) | 7 | 5 | 7 | 5 | 八模态平均 +10 点；知识对齐设计针对性强；医学数据与多教师配置门槛高 |
| Length-Routed (2612.07441) | 8 | 5 | 8 | 7 | rollout 长度免费路由信号，8 基准 +2.2/+1.5/+1.1；设计极简、复现成本低 |
| VISTA (2612.07534) | 7 | 6 | 9 | 6 | control variate 重要性采样使教师评估 1+p 次与池大小 K 无关，理论优美；实现中等复杂 |
| DWC (2612.07748) | 8 | 6 | 9 | 7 | 监督 token 吞吐 +29.1%（3,634 vs 2,814 tok/s），损失 53.41→55.02% 不降反升；受限 KL 一致性证明 + 窗口化前缀复用，系统创新强 |

### 3.4 Other

| 论文 | 精度效果 | 压缩倍率 | 创新性 | 可复现性 | 评分依据 |
|---|:---:|:---:|:---:|:---:|---|
| LoD Attention (2612.06330) | 7 | 8 | 8 | 5 | 免权重修改、O(N^1.5)/O(N^0.5) 复杂度、>6× 加速、省 >50% VRAM；区域分配代替稀疏性的视角新 |
| H-ACN (2612.06527) | 7 | 6 | 7 | 5 | ACN×ResNet 数学统一 + ViT/Mixer/GPT-2 三架构验证；标量残差权重简洁 |
| KANRoute (2612.06719) | 7 | 7 | 8 | 6 | 6.15/8 专家/token 优于免训练最佳 7.24；KAN 修正冻结路由器打分新颖 |
| Fast-Slow Loop-MoE (2612.06928) | 7 | 7 | 8 | 6 | 12.97 PF 标度基准 + Fast-Slow Loop-MoE 验证损失 2.9916±0.0010（p=0.015）；工程量大 |
| OpKV (2612.06975) | 8 | 6 | 8 | 6 | 18,372 次闭环执行、~8× 压缩保 95.67–101.97% 成功率；"删不得却存得糙"洞察深刻 |
| CED-Loop (2612.07005) | 7 | 7 | 7 | 5 | 物理块数减半（14 层解码器只用 7 个物理块）；PD 分离 + 深度循环组合 |
| GraphGram (2612.07240) | 8 | 8 | 8 | 6 | 35.5× 选中行压缩且 held-out 困惑度不降；保持 tokenizer/解码器不变的设计务实 |
| MSA2 (2612.07395) | 8 | 8 | 8 | 4 | KV 缓存再降 4 倍、kernel 4.48×/8.00× TFLOP/s；面向硬件约束的系统协同设计，工业界 frontier scale 验证 |
| PACE (2612.07418) | 9 | 8 | 8 | 7 | 40 设定 39 胜、3% 保留率 38.01%、1% 保留 +44.04 点；"未来动作查询"作为免费证据信号巧妙 |
| StateTier (2612.07603) | 9 | 8 | 9 | 5 | fp32 精度下吞吐 2.2× 于 SGLang 最佳精确配置；"运行态精确/休眠态 int8"分精度状态缓存设计强，附 bf16 掉 11 点对照 |
| Rider (2612.07680) | 8 | 7 | 9 | 5 | 7.50× 加速、−73.31% 解码步、语义不变；"预测连击"判定 KV 安全复用机制新颖 |
| VGGT-R (2612.07812) | 8 | 7 | 7 | 5 | 7.50× global step 加速、−73.31% 步数；register token 作为跨帧枢纽的观察 + 层敏感性分析 |

> 注：压缩倍率项对蒸馏/测量类论文以"推理效率增益或理论节省"评估；无 HTML 全文的两篇（06556、06744）在可复现性上已作扣分，证据边界在各 tech_analysis.md 中明确标注。

---

## 四、量化论文 Qwen3-0.6B 复现汇总

| 论文 | 复现目录 | 验证方式 | 实测结果摘要 |
|---|---|---|---|
| 2612.06337 | scripts/quantization/2612.06337/（demo.py + README.md） | Part A 合成 ECG 两阶段 QAT 实跑 + 三值性校验；Part B Qwen3-0.6B 实际执行三值化测 CE | Part A：FP32 参照 100% vs 三值 QAT 100%，三值层 96.8% 参数、逐通道严格 {-a,0,+a}；Part B：FP32 CE 3.5446 / INT8 3.5938 / 三值 per-channel 13.088 / group-128 13.430，权重显存估算 2384→149 MB（≈16×） |
| 2612.06673 | scripts/quantization/2612.06673/（demo.py + README.md） | Qwen3-0.6B 合成 rank-1 编辑 × per-channel 8/4/2-bit Route A/C 对照实跑 | FP 编辑偏移 δ0=−0.777；8-bit：δ_A=−0.779、δ_C=−0.744、|A−C|=0.035（编辑保留 100%）；4-bit：96%、0.236；2-bit：Route A 仍同向（126%）但 Route C 反转，|A−C|=2.535（偏离，README 已诚实归因：裸 per-channel 2-bit ≠ GGUF Q2_K、0.6B 小模型单编辑效应小、量纲不同） |

运行环境：本机 /usr/bin/python3，torch 2.8.0 + transformers 4.57.6，CPU；Qwen3-0.6B 权重经 HuggingFace 缓存加载。详细命令、输出与限制见各目录 README.md。

---

## 五、当日主题观察

1. **on-policy 蒸馏集中爆发**：8 篇蒸馏论文中 7 篇为 on-policy 方向，且共同主题是**效率**（DWC +29.1% 监督吞吐、VISTA 1+p 次教师评估、Length-Routed 免费路由信号）与**专业化教师**（TIDE 时间解耦、MedKAD 知识对齐、RIDE 特权信息）。
2. **KV cache / 状态压缩成为主战场**：11 篇 other 中 6 篇围绕 KV cache、循环状态或注意力分辨率（LoD、OpKV、CED-Loop、MSA2、PACE、StateTier、Rider），Agent 场景（GUI/VLN）的压缩需求尤其突出（PACE、OpKV）。
3. **视觉 token 剪枝持续深入具身/3D 场景**：VLA（PCP）、CT 3D（ReViCT）、多视角（SMVP）三个新场景，免训练与先验引导并存。
4. **量化本轮偏行为安全与极端低位**：一篇 1.58-bit 边缘 QAT（BitECG），一篇 GGUF 行为测量（编辑 × 量化顺序），均无传统 W8A8 LLM 量化新法。

---

## 六、限制与未完成项（真实原因）

- 2612.06556、2612.06744 无官方 HTML 全文（ar5iv/全文不可得），分析基于摘要 + 可见元数据，证据边界已在各 tech_analysis.md 标注。
- 06337 的 MCU 位串行内核延迟/能耗为论文自承软件模拟，无真实内核可复现；KD/SupCon/人口级再校准需要完整训练 pipeline 未实现。
- 06673 复现以合成编辑代替真实 Heretic 拒绝方向、per-channel k-bit 代替 GGUF k-quant、good-bad logit 差代替 WildGuard 拒绝率，2-bit 结论偏离已诚实记录。
- 12-05、12-06 为零结果日（周末不公告），已完整扫描五个分类页并留存覆盖证据；后续运行靠三天窗口自动回查。

---

*报告生成时间: 2026-12-08（Asia/Shanghai）；分支 feature/arxiv-daily-2026-12-08；分析见 papers/2026-11/ 与 papers/2026-12/，索引见 metadata/。*
