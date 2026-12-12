# ASIQ: Adaptive-Scale Integer Quantization and FeFET-RRAM Computing-in-Memory Co-Design for Accurate Low-Bit Transformer Inference

- **arXiv ID**: 2612.16186
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.AR（模拟存内计算 / 量化-硬件协同设计）
- **分析日期**: 2026-12-11
- **分析级别**: 精读（quantization）

## 核心速览

- **研究主题**: 面向模拟存内计算（CIM）的自适应尺度整数量化：低比特整数尾数 + 离散自适应 scale 的权重表示，与 1FeFET-1RRAM 存储单元协同设计。
- **一句话总结**: ASIQ 给每个权重一个"移位兼容"的离散 scale（存进 FeFET 阈值电压态）加低位整数尾数（存进 RRAM 电导态），在 5-bit 总预算下把 ViT-Base L2 量化误差较 INT5 降 24.5%、Qwen2.5-7B 降 28.4%，Qwen3-8B C4 困惑度 16.09→13.38，且在 RRAM 导通比仅 8 时仍保持 69.54% ImageNet 精度（INT5 仅 33.32%）。

## 研究背景与动机 (Background & Motivation)

- 模拟 CIM 把 MVM 直接做进存储阵列，是 Transformer 能效推理的候选路线，但权重表示是瓶颈：LLM 权重呈"大量小数值密集 + 稀疏大 outlier"分布。
- 阵列级统一 INT 量化单一 scale 两难：range 放宽则小权重分辨率下降，range 收窄则 outlier 裁剪误差上升；单纯提高整数位宽要求 RRAM 更精细的电导编程；bit-slicing 增加阵列与外围开销。
- 细粒度 group-wise 量化虽改善局部分辨率，但会割裂模拟累加、引入 scale 相关外围开销，损害 CIM 的并行效率；低比特浮点格式映射到模拟 CIM 又需要非均匀电导编码或额外指数处理。

## 核心方法与创新点 (Methodology & Innovations)

1. **ASIQ 数据格式**：每权重 = 低比特整数尾数 + 从"移位兼容集合"中选取的离散 scale；每个阵列量化块共享一个 base scale。配置记作 M{m}S{s}N{n}：m 位尾数、s 位 scale（2^s 个档位）、n 位共享 base。例如 M3S2N2 = 3 位尾数 + 4 档 scale + 2 位 base，合计 5-bit 权重预算（对齐 INT5 对比）；M2S2N2 为 4-bit（对齐 INT4）。
2. **逐权重贪心选择**：对每个权重遍历候选 scale，取重建误差最小的 (scale, mantissa) 组合——等价于在均匀网格上做"局部可移位的非均匀量化"，同时保持阵列内模拟累加不被分组切碎。
3. **1FeFET-1RRAM 单元协同设计**：scale 档位存于 FeFET 阈值电压态、尾数存于 RRAM 电导态，把 RRAM 精度要求限制在低位尾数存储；栅压扫描实现阈值选择的多步读出（threshold-selective cumulative readout），配合本地移位累加（shift-and-accumulate）在同一阵列内并行完成 scale×mantissa；成对单元共享同一 FeFET 阈值态、以电导差编码带符号尾数。
4. **系统的器件-算法联合评估**：28 个模型、64 个模型-任务组合统一配置横评；用 CIM 仿真器注入 RRAM 非理想性（电导变化、有限导通比），并用实测 FeFET 特性支撑读出方案。

## 实验设计与结果 (Experiments & Results)

- **固定配置横评**：M2S2N2 在全部 64 组合上优于 INT4；M3S2N2 在 64 组合中 61 个优于 INT5（配置跨模型任务固定）。
- **量化误差**：5-bit 预算下，ViT-Base L2 误差较 INT5 降 24.5%，Qwen2.5-7B 降 28.4%；误差诊断显示 M3S2N2 让中心窗口从 INT5 的 5 级细化到 9 级，对底部 90% 权重的平方误差降 68.8%（收益主体来自小权重分辨率而非 outlier）。
- **精度数字**：ViT-Base ImageNet Top-1 从 76.11% 提到 77.75%；4-bit 档 Qwen2.5-7B C4 困惑度从 224.82（INT4）降到 17.91；Qwen3-8B C4 困惑度 INT5 为 16.09、ASIQ 13.38。
- **器件鲁棒性**：导通比 8、注入电导非理想性下，M3S2N2 保持 69.54% ImageNet 精度，对照 INT5 33.32%、1-bit-sliced INT5 54.70%；M2S1N4 达 76.18% vs INT5 43.44%。
- **硬件开销**：M3S2N2 在阵列尺寸权衡点取得 77.05% 精度 vs INT5 74.36%，EDAP 1.24 vs 4.10——精度高 0.56 个百分点且 EDAP 低 69.8%。

## 局限性与未来展望 (Limitations & Future Work)

- 离散 scale 集合档位有限（S2 仅 4 档），表达能力受 s 位约束；继续增大 s 会侵蚀尾数位宽。
- 器件非理想性（电导变化、导通比 8）仍带来明显精度损失（69.54% vs 理想 77% 量级），读出电路的多步扫描也引入延迟。
- 方案深度绑定模拟 CIM 物理特性，数字 GPU/TPU 上无法直接复用其收益；对数字推理栈的启示主要在"移位兼容 scale"这一表示层。

## 学术启发 (Takeaways for My Research)

- **量化收益的主体可能在"沉默的大多数"**：误差诊断表明 bottom 90% 权重平方误差降 68.8%，而 outlier 组反而误差上升——为低比特权重设计格式时，应先用误差分布诊断决定预算分配，而非默认 outlier 是主要敌人。
- **"表示-单元"协同设计范式**：把 scale 存进 FeFET 阈值态、尾数进 RRAM 电导态，使每权重自适应 scale 在模拟域几乎免费；做量化-硬件联合工作时，值得先问"哪些信息有便宜的物理载体"。
- **移位兼容 scale 是可迁移思想**：即使全数字实现，把 per-weight scale 限制为 2 的幂移位 + 少量档位，可用极低位开销逼近细粒度量化的局部分辨率。
