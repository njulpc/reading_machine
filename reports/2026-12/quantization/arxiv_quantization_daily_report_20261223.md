# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-23
- **运行日（R）**: 2026-12-24（本地时区 Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-21 ~ 2026-12-23（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入，公告日期不作依据）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-24

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 72 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1185 个 |
| 本次三天窗口 v1 候选总数 | 1270 篇（12-21: 528 / 12-22: 652 / 12-23: 90） |
| 窗口内与历史重复的 ID（已排除） | 21 个：2612.33424, 2612.33447, 2612.33476, 2612.33574, 2612.33628, 2612.33695, 2612.33771, 2612.33774, 2612.33895, 2612.33950, 2612.34098, 2612.34146, 2612.34239, 2612.34279, 2612.34404, 2612.34507, 2612.34513, 2612.34553, 2612.34558, 2612.34850, 2612.34918 |
| 本次新增分析 | 47 篇 |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

重复 ID 全部来自 v1=2026-12-21，即昨日分支（feature/arxiv-daily-2026-12-23）已分析集合，与"历史去重只认 tech_analysis.md 真实存在"的规则一致；metadata 中有 ID 而无 tech_analysis.md 的情况不计为已完成。

## 二、逐日分布与分类

- 新增按 v1 提交日：2026-12-21 → 13 篇；2026-12-22 → 27 篇；2026-12-23 → 7 篇
- 按类别：量化（精读+复现）11 篇；剪枝 10 篇；蒸馏 8 篇；其他 18 篇
- 按分析级别：六节精读 11 篇；三节基础分析 36 篇

## 三、论文总表（47 篇新增）

| arXiv ID | 标题 | 类别 | 级别 | v1 日期 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|
| 2612.36110 | Agentic Optimization for Hardware-Aware Large Language Model Compression | 量化 | 精读 | 2026-12-22 | 8 | 8 | 9 | 5 |
| 2612.36638 | Learning Layer-Specific Ternary Thresholds via Hypernetwork Meta-Optimization | 量化 | 精读 | 2026-12-22 | 9 | 8 | 8 | 6 |
| 2612.35715 | HAMP: Hessian Aware Automatic Mixed Precision QAT for Resource Constrained AI Systems | 量化 | 精读 | 2026-12-22 | 8 | 8 | 7 | 7 |
| 2612.35525 | TRACER: Temporal Response-Aware Calibration for Error Reduction in Quantized Causal World Models | 量化 | 精读 | 2026-12-22 | 8 | 8 | 9 | 4 |
| 2612.37417 | Two-pass Trajectory Calibration for Post-training Quantization | 量化 | 精读 | 2026-12-23 | 9 | 8 | 9 | 7 |
| 2612.35145 | PTQ4SAM3D: Post-Training Quantization for 3Dfying Anything Model | 量化 | 精读 | 2026-12-22 | 8 | 7 | 8 | 4 |
| 2612.36316 | AquaPIC: Boosting On-device LLM Quantization via Prefetching Input-wise Compensation | 量化 | 精读 | 2026-12-22 | 8 | 8 | 8 | 4 |
| 2612.36908 | DepthQuant: Depth Error Propagation for Mixed-Precision Bit Allocation | 量化 | 精读 | 2026-12-22 | 9 | 8 | 8 | 5 |
| 2612.36310 | Where Precision Matters: Selection-Regret Learning for Quantized SAM 2 | 量化 | 精读 | 2026-12-22 | 8 | 7 | 9 | 4 |
| 2612.35884 | Where Low-Bit VLA Policies Fail: Layer Isolation and Conditional Recovery on LIBERO-Spatial | 量化 | 精读 | 2026-12-22 | 7 | 5 | 7 | 6 |
| 2612.33490 | Vision at the Edge of Compression | 量化 | 精读 | 2026-12-21 | 8 | 10 | 8 | 7 |
| 2612.36580 | OmniZPD: Token Compression via Policy Optimization and Self-Distillation for Omni-Modal Reasoning | 剪枝 | 基础分析 | 2026-12-22 | 8 | 8 | 8 | 5 |
| 2612.37744 | Nested-MoE: Learning a Model Family Across Memory Budgets from One Pretrained MoE | 剪枝 | 基础分析 | 2026-12-23 | 9 | 9 | 9 | 5 |
| 2612.35343 | ADP: Activation-Driven Neuron Pruning | 剪枝 | 基础分析 | 2026-12-22 | 7 | 7 | 7 | 6 |
| 2612.35161 | On Validation-Guided Control of Activation-Aware Iterative Unstructured Pruning: An Empirical Study | 剪枝 | 基础分析 | 2026-12-22 | 5 | 6 | 6 | 8 |
| 2612.37219 | InfoGainVLA: Maximizing Visual Information Gain through Action Guided Multi-View Sparsification | 剪枝 | 基础分析 | 2026-12-22 | 8 | 8 | 8 | 5 |
| 2612.36953 | FuturePS: Source-Level Causal Patch Sampler for Efficient Active Video Perception | 剪枝 | 基础分析 | 2026-12-22 | 9 | 9 | 8 | 4 |
| 2612.35508 | What Matters in Query-Agnostic Visual Token Compression | 剪枝 | 基础分析 | 2026-12-22 | 7 | 6 | 7 | 7 |
| 2612.35462 | Where to Look: Gradient-Guided Visual Token Allocation in Vision-Language Models | 剪枝 | 基础分析 | 2026-12-22 | 7 | 6 | 7 | 5 |
| 2612.33969 | Let Tokens Compete Across Frames: Event-Structured Visual Memory Compression for VLN | 剪枝 | 基础分析 | 2026-12-21 | 8 | 8 | 8 | 7 |
| 2612.35162 | What Dice Misses: Small-Lesion Loss in Compressed Whole-Body PET/CT Segmentation | 剪枝 | 基础分析 | 2026-12-22 | 8 | 7 | 8 | 7 |
| 2612.36722 | CS-OPD: On-Policy Distillation with Calibrated Set Supervision | 蒸馏 | 基础分析 | 2026-12-21 | 8 | 5 | 8 | 6 |
| 2612.37194 | HI-OPD: Hindsight-Informed On-Policy Distillation for Long-Horizon LLM Agent | 蒸馏 | 基础分析 | 2026-12-22 | 9 | 5 | 8 | 4 |
| 2612.33946 | WorldOPD: On-Policy Distillation for Agents in Teacher-Simulated Worlds | 蒸馏 | 基础分析 | 2026-12-21 | 8 | 5 | 9 | 3 |
| 2612.35151 | Contrastive Self-Distillation from User Feedback | 蒸馏 | 基础分析 | 2026-12-22 | 8 | 5 | 9 | 7 |
| 2612.34439 | SelfSCRIBE: Self-Distillation Policy Optimization from Verified Teacher Rollouts | 蒸馏 | 基础分析 | 2026-12-21 | 8 | 5 | 8 | 7 |
| 2612.36522 | Benchmarking Multi-Teacher On-Policy Distillation for Practical Capability Consolidation | 蒸馏 | 基础分析 | 2026-12-22 | 7 | 4 | 8 | 6 |
| 2612.35009 | Analyzing and Stabilizing Classifier Score Distillation for Text-to-Image Synthesis | 蒸馏 | 基础分析 | 2026-12-21 | 7 | 6 | 8 | 5 |
| 2612.36228 | STA: Stage-Turn-Anchor Scheduling for Knowledge Distillation in Multi-Turn Domain-Specific Dialogue | 蒸馏 | 基础分析 | 2026-12-22 | 8 | 6 | 7 | 4 |
| 2612.36074 | BridgeChain: Online Bridge-Evidence Recovery for Constant-Budget KV Cache Compression | 其他 | 基础分析 | 2026-12-22 | 8 | 8 | 8 | 6 |
| 2612.35756 | DemandKV: Learned Sparse Attention with Tiered KV Caching for LLM Serving | 其他 | 基础分析 | 2026-12-22 | 9 | 9 | 8 | 3 |
| 2612.35527 | StrideKV: Accelerating Batched Long-Context Decoding via Periodic Reuse of Retrieved KV Cache | 其他 | 基础分析 | 2026-12-22 | 8 | 8 | 8 | 5 |
| 2612.34721 | FolioKV: State-Complete Prefix Reuse for Disaggregated Sparse-Attention Serving | 其他 | 基础分析 | 2026-12-21 | 8 | 8 | 8 | 3 |
| 2612.34363 | Co-Optimizing Compute and Network for Fast KV Cache Migration Across LLM Agents | 其他 | 基础分析 | 2026-12-21 | 8 | 7 | 8 | 3 |
| 2612.37542 | GroupIndex: Accelerating Sparse Attention via Learned Cross-Query Indexing | 其他 | 基础分析 | 2026-12-23 | 8 | 8 | 8 | 5 |
| 2612.35758 | Just-in-Time Speculative Decoding | 其他 | 基础分析 | 2026-12-22 | 8 | 6 | 8 | 6 |
| 2612.37709 | FuseSpec: Draft and Verify in Parallel with a Unified Model for Efficient Self-Speculative Decoding | 其他 | 基础分析 | 2026-12-23 | 8 | 6 | 8 | 4 |
| 2612.33910 | Making Self-Drafting Fast on a Hybrid Model: A Study of Uno on Qwen3.8-27B | 其他 | 基础分析 | 2026-12-21 | 7 | 6 | 7 | 4 |
| 2612.36890 | RAPID: Relaxed Acceptance for KL-Bounded Speculative Decoding with Target-Trajectory Distillation in Text-to-Speech | 其他 | 基础分析 | 2026-12-22 | 8 | 5 | 8 | 6 |
| 2612.33740 | SPADE: Sparse Attention for Video Diffusion Transformers Without the Knee | 其他 | 基础分析 | 2026-12-21 | 9 | 9 | 9 | 6 |
| 2612.36450 | SFFS: Sparse FlashAttention with FP8 Softmax | 其他 | 基础分析 | 2026-12-22 | 7 | 7 | 8 | 5 |
| 2612.37363 | Info-Store: Multimodal Information Stores for Long Context Compression | 其他 | 基础分析 | 2026-12-23 | 8 | 9 | 8 | 4 |
| 2612.34056 | Super-Mem: A Structure-Preserving Agent Memory Framework for Long-Term Large Language Model Agents | 其他 | 基础分析 | 2026-12-21 | 8 | 7 | 8 | 5 |
| 2612.34425 | Reinforcing Memory-Based Search Agents via Retained-State Credit Assignment | 其他 | 基础分析 | 2026-12-21 | 8 | 6 | 8 | 5 |
| 2612.37426 | Beyond the Smoothness-Recall Paradox: Dual-Regime Composable NTK Memory for Long-Context Transformers | 其他 | 基础分析 | 2026-12-23 | 9 | 8 | 9 | 4 |
| 2612.33815 | Progressive 4D Gaussian Splatting for Dynamic Scene Rendering | 其他 | 基础分析 | 2026-12-21 | 8 | 8 | 7 | 4 |
| 2612.37607 | AttuneKV: Receiver-Aware KV-Cache Handoff for Efficient Multi-Agent Inference | 其他 | 基础分析 | 2026-12-23 | 8 | 8 | 8 | 4 |

评分（1-10）依据见第五节；分析全文见 papers/2026-12/<类别>/<arxiv_id>/tech_analysis.md。

## 四、量化论文一句话结论（11 篇精读）

- **2612.36110** Agentic Optimization for Hardware-Aware Large Language Model Compression：ACO：LLM 只选搜索方向的联合压缩策略优化，19% GPU 时间恢复全部 Pareto 最优
- **2612.36638** Learning Layer-Specific Ternary Thresholds via Hypernetwork Meta-Optimization：超网络元学习逐层三值阈值，4,610 参数超 LSQ +3.7~4.9 点
- **2612.35715** HAMP: Hessian Aware Automatic Mixed Precision QAT for Resource Constrained AI Systems：HAMP：全自动 Hessian 混合精度 QAT，回归任务 R² 从 −172 恢复到 0.99
- **2612.35525** TRACER: Temporal Response-Aware Calibration for Error Reduction in Quantized Causal World Models：TRACER：因果世界模型 K/V 量化的时序敏感度低秩校准，W4A8 显存 −59%
- **2612.37417** Two-pass Trajectory Calibration for Post-training Quantization：2PTC：码本在补偿轨迹上重拟合，2-bit 下 36/36 组困惑度全降（GPTQ 平均 −15.5%）
- **2612.35145** PTQ4SAM3D: Post-Training Quantization for 3Dfying Anything Model：PTQ4SAM3D：跨流重参数化+几何保持重建，RTX 5090 上 1.72× 加速
- **2612.36316** AquaPIC: Boosting On-device LLM Quantization via Prefetching Input-wise Compensation：AquaPIC：预取式输入分片低秩补偿，2-bit 零样本 +6.8 点、延迟仅 +2.26%
- **2612.36908** DepthQuant: Depth Error Propagation for Mixed-Precision Bit Allocation：DepthQuant：深度误差传播驱动的混合精度分配，2.5-bit 困惑度最多 −40.6%
- **2612.36310** Where Precision Matters: Selection-Regret Learning for Quantized SAM 2：SAM 2 选择后悔混合精度：4.79 bit 下视频 J&F 71.1，基线同预算 <2.4
- **2612.35884** Where Low-Bit VLA Policies Fail: Layer Isolation and Conditional Recovery on LIBERO-Spatial：VLA 低比特失败诊断：单个时间步投影 4-bit 即 97/100→0/100
- **2612.33490** Vision at the Edge of Compression：残差 k-means 图像嵌入压到 2.5 字节仍保 78% 零样本精度（614×）

## 五、评分依据

- **2612.36110**（以 19% GPU 时间恢复全部 Pareto 最优策略（精度8）；联合权重量化+低秩KV+稀疏注意力（压缩8）；LLM 选方向+确定性选值的解耦规划（创新9）；注册表+规划框架工程重（复现5））
- **2612.36638**（超 LSQ +3.7~4.9 点、三值差距压缩 3-4 倍（精度9）；三值 16× 理论存储（压缩8）；超网络元学习层专属阈值（创新8）；双层元优化可复现但训练管线复杂（复现6））
- **2612.35715**（回归任务 R² 从 −172 恢复到 0.99（精度8）；SRAM 降 1.3-5.5×（压缩8）；全自动预算二分搜索（创新7）；贪心+Hessian 代理可复现（复现7））
- **2612.35525**（4 世界模型×4 量化器一致提升（精度8）；W4A8 峰值显存 −59%（压缩8）；因果注意力敏感度引导低秩预算（创新9）；轨迹校准工程复杂（复现4））
- **2612.37417**（2-bit 下 36/36 组困惑度全降、平均 −15.5%（精度9）；码本存储不变、仅多一次离线遍（压缩8）；轨迹失配的观察+即插即用修正（创新9）；开源且引擎标准（复现7））
- **2612.35145**（各精度全面优于基线（精度8）；PTQ 部署化+1.72× 加速（压缩7）；跨流重参数化零开销（创新8）；SAM3D 专用架构（复现4））
- **2612.36316**（2-bit 零样本较最强同秩基线 +6.8 点（精度8）；二级存储容量换补偿能力（压缩8）；IPC 预取式分片补偿（创新8）；系统管线复杂（复现4））
- **2612.36908**（2.5-bit 困惑度最多 −40.6%、2-bit 最高 +11.6 点（精度9）；混合精度位预算内分配（压缩8）；深度误差传播信号（创新8）；逐层传播测量成本（复现5））
- **2612.36310**（4.79 bit 下视频 J&F 71.1、同预算基线 <2.4（精度8）；平均 4.79 bit（压缩7）；选择后悔目标+联合位宽学习（创新9）；SAM2 专用（复现4））
- **2612.35884**（定位 VLA 量化致命层（精度7，诊断非方法）；未测压缩收益（压缩5）；配对闭环隔离/恢复协议（创新7）；协议简单可迁移（复现6））
- **2612.33490**（2.5 字节保 78% 零样本精度（精度8）；最大 768×/十亿图 2.5 GB（压缩10）；残差 k-means+前缀有效（创新8）；算法简单（复现7））
- **2612.36580**（20% token 保 91.8% 精度（精度8）；2.79× prefill（压缩8）；策略优化+自蒸馏有界奖励（创新8）；选择器训练管线（复现5））
- **2612.37744**（半容量保教师 97.1% 精度（精度9）；BF16 权重显存 −45.9%（压缩9）；嵌套 MoE 家族+校验保护蒸馏（创新9）；两阶段框架工程（复现5））
- **2612.35343**（FLOPs-精度折中匹配/超基线（精度7）；结构化神经元剪枝（压缩7）；激活驱动正则（创新7）；正则化训练简单（复现6））
- **2612.35161**（硬阈值控制器不稳定、等预算对照更优（精度5，负面结果）；保留 37-69% 权重（压缩6）；验证引导控制的局限实证（创新6）；方法简单高可复现（复现8））
- **2612.37219**（87.5% 剪枝保 95.9% 成功率（精度8）；1.89× 加速（压缩8）；跨视角信息增益优先级（创新8）；小选择器训练（复现5））
- **2612.36953**（70% 丢弃保 97.6%（精度9）；FLOPs −73.8%+传输带宽节省（压缩9）；源级因果 patch 采样（创新8）；采集器训练（复现4））
- **2612.35508**（七基准记录各选择得失（精度7）；query-agnostic 压缩（压缩6）；要素分离对照方法论（创新7）；受控实验易复现（复现7））
- **2612.35462**（T=256 时 76.8% vs 均匀 44.2%（精度7）；token 预算重分配（压缩6）；免标签梯度放置（创新7）；细图成本 10×（复现5））
- **2612.33969**（成功率 +2.72 点、token −62.2%（精度8）；免训练（压缩8）；事件锚定时空压缩（创新8）；免训练高可复现（复现7））
- **2612.35162**（Dice 不变但小病灶召回 −8.4 点（精度8）；MACs 减半（压缩7）；病灶粒度压缩实证+理论界（创新8）；协议严格开源（复现7））
- **2612.36722**（无热启动 +4.82%/+14.11%（精度8）；蒸馏方法非压缩（压缩5）；校准集合监督理论（创新8）；OPD 训练标准（复现6））
- **2612.37194**（4B 学生超 30B 教师（精度9）；蒸馏非压缩（压缩5）；事后信用+动态模仿权重（创新8）；长程训练贵（复现4））
- **2612.33946**（教师模拟世界超真实回放（精度8）；蒸馏非压缩（压缩5）；教师即环境范式（创新9）；系统复杂（复现3））
- **2612.35151**（一致超 SDPO（精度8）；蒸馏非压缩（压缩5）；对比去混杂理论优雅（创新9）；零额外成本低可复现（复现7））
- **2612.34439**（LiveCodeBench 55.0 vs 51.5（精度8）；蒸馏非压缩（压缩5）；教师写答案+可验证（创新8）；开源（复现7））
- **2612.36522**（三大发现重塑 MOPD 问题定义（精度7）；基准非方法（压缩4）；12,915 TPU 时工业基准（创新8）；平台将开源（复现6））
- **2612.35009**（两族稳定化都有效但有折中（精度7）；采样步数压缩（压缩6）；CSD 机理分析（创新8）；扩散蒸馏管线（复现5））
- **2612.36228**（8B 学生距 32B 教师 1.0 点（精度8）；部署成本降低（压缩6）；三组件调度（创新7）；私有数据+真人评测（复现4））
- **2612.36074**（五跳召回 +9.66 点（精度8）；常预算 KV 压缩（压缩8）；LSE 桥证据恢复（创新8）；免训练高可复现（复现6））
- **2612.35756**（宏平均精度对齐 Full-KV（精度9）；索引仅占 BF16 KV 6.6-13.3%（压缩9）；学习路由+分层缓存服务（创新8）；服务系统工程重（复现3））
- **2612.35527**（精度差 <0.60 点、吞吐 +34.4-66.0%（精度8）；周期复用检索（压缩8）；s=2 共享调度洞察（创新8）；批量内核工程（复现5））
- **2612.34721**（冷 1M TTFT −44.1-44.6%（精度8）；20 GiB 下 makespan −21.7%（压缩8）；状态完整前缀契约（创新8）；分布式系统复杂（复现3））
- **2612.34363**（TTFT 最多 −80.7%（精度8）；投影权重 ≤0.04% 显存（压缩7）；四路线协同调度（创新8）；多节点系统工程（复现3））
- **2612.37542**（精度对齐全扫描、1M 索引器 15.7×（精度8）；跨 query 共享扫描（压缩8）；并集式替代索引器（创新8）；离线训练轻量（复现5））
- **2612.35758**（2.0-2.7× 加速（精度8）；免训练（压缩6）；在线核回归草稿闭式更新（创新8）；方法简单高可复现（复现6））
- **2612.37709**（较 DSpark 快 30-51%（精度8）；额外参数 −34-64%（压缩6）；验证起草同 forward（创新8）；LoRA+微验证器工程（复现4））
- **2612.33910**（单请求 3.6× 于 AR（精度7）；半深度草稿低精度服务（压缩6）；GDN 混合模型自草稿（创新7）；vLLM 改造（复现4））
- **2612.36890**（TTS 1.96× 加速（精度8）；KL 预算内接受率最大化（压缩5）；最优接受准则推导（创新8）；代码开源（复现6））
- **2612.33740**（97% 稀疏零破裂、LPIPS −71%（精度9）；27× kernel 加速（压缩9）；膝折机理+摘要近似（创新9）；免训练+kernel 开源（复现6））
- **2612.36450**（平均仅掉 0.72 点（精度7）；跳过 92.6% 指数+40.2% PV 块（压缩7）；FP8 softmax 稀疏（创新8）；数值仿真阶段（复现5））
- **2612.37363**（40× 压缩超训练式方法（精度8）；软提示记忆极紧凑（压缩9）；保留/提取解耦（创新8）；适配器预训练（复现4））
- **2612.34056**（BLEU 最高 +6.95 点（精度8）；记忆压缩（压缩7）；结构保真分诊断（创新8）；框架实现中等（复现5））
- **2612.34425**（平均 EM 45.41/48.89%（精度8）；记忆压缩（压缩6）；保留态信用分配（创新8）；RL 训练管线（复现5））
- **2612.37426**（8× 下 LongBench 双模型第一（精度9）；3.6-9.0× 更少活跃解码槽（压缩8）；双域 NTK 闭式解+理论界（创新9）；理论实现复杂（复现4））
- **2612.33815**（跨渐进级别高保真（精度8）；单一渐进表示替代多码率模型（压缩8）；时空重要性分层+级蒸馏（创新7）；4DGS 管线（复现4））
- **2612.37607**（TTFT 2.92×、消息 KV 显存减半（精度8）；接收端双决策（压缩8）；一次观测双排序（创新8）；服务系统工程（复现4））

## 六、量化复现（Qwen3-0.6B，CPU 假量化）

| arXiv ID | 复现内容 | 状态 | 关键结果 |
|---|---|---|---|
| 2612.36110 | ACO 方向式联合压缩策略搜索 | 已完成 | 方向搜索 7 次测量逼近全域预言机最优（24 次），与论文 19% GPU 时间恢复 Pareto 最优方向一致 |
| 2612.36638 | 超网络层专属三值阈值（双层元优化） | 已完成 | 玩具任务元学习阈值末轮损失 1.3059 < 静态 1.3107；Qwen 迁移层均误差 0.4868 < 静态 0.5571；三值 PTQ 困惑度爆炸证实必须配 QAT |
| 2612.35715 | HAMP Hessian 感知自动混合精度 | 已完成 | 平均 8-bit HAMP PPL 34.43 < 均匀 4-bit 36.23；平均 2-bit 与均匀同崩——验证"预算须自动选定"的核心思想 |
| 2612.35525 | TRACER 时序敏感度 KV 低秩校准 | 已完成 | 低秩补偿误差 1.0→0.517；短文本注意力平坦致敏感度加权≈均匀，如实记录；校准方向与论文一致 |
| 2612.37417 | 2PTC 两遍轨迹校准（GPTQ 引擎） | 已完成 | 机制核验：轨迹相对静态权重偏移 W3=0.22/W2=0.56——论文观察成立；W3 GPTQ 36.42 显著优于 RTN 38.91；缩放型码本下轨迹重拟合无增益（诚实负面，论文增益依赖 learned codebook 表达力） |
| 2612.35145 | PTQ4SAM3D 思想迁移（CSR+GPR） | 已完成 | GPR 特征对比度加权 W4 PPL 33.70 < 朴素 RTN 35.03、W3 36.00 < 37.37——任务结构加权重建有效；CSR 本设定中性 |
| 2612.36316 | AquaPIC 输入分片低秩补偿（IPC） | 已完成 | W2：IPC MSE 0.0072 < 全局低秩 0.0097 < 无补偿 0.0225；W3 同趋势——分片补偿在最难位宽增益最大 |
| 2612.36908 | DepthQuant 深度误差传播位分配 | 已完成 | 诚实负面：10 层小设定下两种贪心分配均差于均匀 3-bit（信号噪声>收益）；信号实现与结果已记录供更大规模复用 |
| 2612.36310 | 选择后悔目标的混合精度分配 | 已完成 | 后悔信号分配 PPL 38.30/top-1 0.807 全面优于 MSE 信号 46.35/0.756——选择导向位分配保护决策接口 |
| 2612.35884 | VLA 层隔离+条件恢复协议（LLM 迁移） | 已完成 | 保护隔离 Top-1 层恢复 43.2% 损伤、保护最弱层 −4.6%——印证论文"两协议回答不同问题"；损伤集中度高与论文一致 |
| 2612.33490 | 残差 k-means 极端压缩 vs PQ | 已完成 | RMSE：RK 全面优于 PQ（4B 0.0183 vs 0.0316；8B 0.0054 vs 0.0284）；语义保持 4B 达 0.985——大首码本优势验证 |

复现代码：scripts/quantization/<arxiv_id>/（README.md + demo.py + run.log + results.json），共享工具 scripts/quantization/_common.py。环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6）。所有量化为假量化（数值真实约束到量化网格后参与计算，与 packed-int kernel 数值等价）。负面/中性结果如实记录，未伪造。

## 七、整体分析

**本窗口主题分布**：量化 11 篇中"校准目标对齐误差真实传播路径"成为最强主线——2PTC（码本拟合 vs 补偿轨迹失配）、TRACER（未来查询响应加权 KV 误差）、DepthQuant（深度误差传播位分配）、选择后悔（决策接口退化早于表示退化）、VLA 诊断（敏感度集中于个别投影层）五篇从 PTQ 码本、KV 校准、位分配、选择头、闭环策略五个角度独立指向同一结论：**低比特量化的损害不在数值误差大小，而在误差落点与决策结构的交互**。这一收敛是本窗口量化方向最重要的信号。

**精度效果**：DepthQuant（2.5-bit 困惑度 −40.6%）与 2PTC（2-bit 36/36 组全降）给出本窗口最大的低比特数字增益；选择后悔（4.79 bit 视频 J&F 71.1 vs 基线 <2.4）展示了选择型模型量化的特殊失败模式与解法。

**压缩倍率**：残差 k-means（768×）与 DemandKV/Nested-MoE（服务/家族级 1.3-2× 显存）分属表示压缩与系统压缩两端；HAMP 的 SRAM 1.3-5.5× 是 MCU 端最实际的收益。

**创新性**：2PTC 的轨迹失配观察与 Duo-NTK 的平滑-召回悖论理论刻画（含不可约 MSE 下界证明）是本窗口理论/观察密度最高的两篇；WorldOPD（教师即环境）与 GroupIndex（并集而非平均）是方法论上最出人意料的。

**可复现性**：11 篇量化全部完成 Qwen3-0.6B 复现（7 篇正向验证、3 篇诚实负面/中性、1 篇机制验证）；负面结果（DepthQuant 小设定、2PTC 缩放码本、TRACER 短文本）均给出了原因分析而非隐藏，复现限制在各 README 中逐条声明。

**非量化三桶**：剪枝 10 篇中 token 级剪枝占 7 篇（视觉/VLA/视频/全模态），实证警示类工作突出（PET/CT 小病灶召回、验证引导剪枝负面结果）；蒸馏 8 篇几乎被 on-policy 蒸馏（OPD）家族主导（CS/HI/World/MOPD 基准占 4 篇），工业界 MOPD 基准的三大发现（朴素 MOPD 已近教师组合、收敛速度差异巨大、多轮 agentic 任务尖锐退化）值得作为后续蒸馏研究的出发点；其他 18 篇中 KV cache 服务/迁移（7 篇）与投机解码（4 篇）合计过半，长上下文推理工程仍是压缩社区的主战场。

## 八、检索证据（arXiv 官方 HTML 网页，未使用 API）

- 分类页扫描：cs.LG、cs.CL、cs.CV、cs.AI、cs.AR 的 /list/<cat>/new 与 /list/<cat>/recent（含 cross-lists 与分页），共 85 个列表页快照，覆盖公告日 12-21（653 条）/12-22（1409 条）/12-23（661 条）
- abs 页抓取：2723 篇成功、0 失败；v1 提交时间取自各 abs 页 Submission history
- 语义判定：关键词预筛 345 篇全部人工复核 + 904 篇零命中标题逐条复核（补漏 1 篇：2612.37607 AttuneKV）
- 归窗：窗口候选 1270 篇（v1∈12-21/12-22/12-23），语义相关 68 篇，排除历史重复 21 篇后新增 47 篇
- 某日零结果判据：截至运行时 arXiv 官方网页未检出（本窗口三日均非零）

## 九、证据链接

- 分析所引数字均来自各论文 arXiv 摘要与 abs 页（https://arxiv.org/abs/<id>），全文可得时辅以官方 HTML；未逐句核对全文处已在各 tech_analysis.md 标注证据边界。
- 历史去重集合来源：72 个远端 feature/arxiv-daily-* 分支 papers 树中的 tech_analysis.md（老分支 2026-07 路径无类别层级，正则已兼容两种结构）。
