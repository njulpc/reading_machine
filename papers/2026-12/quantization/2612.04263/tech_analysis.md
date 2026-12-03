# SparkStreamer: A Unified Acceleration Framework for Streaming Audio-Visual Generation

## 核心速览

- **研究主题**：把离线 33B 音视一体扩散模型（MiniMax-H3）改造为消费级显卡可跑的流式生成器——稀疏注意力与 MXFP8 量化作为训练流水线中的"学习阶段"嵌入，而非事后压缩。
- **一句话总结**：冻结 H3 主干、只训小 adapter 的七阶段流水线（相机适配→块因果分块→RoLA 稀疏注意力→一致性蒸馏 30→4 步→MXFP8 QAT+自回归 self-forcing/DMD→混合长度 rollout 到 20 s），发布权重即加速后权重：4×H200 上 20 s 视频 DiT 时间 33.0 s（14.6 fps，22.0× 于原生 H3），4×RTX 5090 上 Stage-5 模型端到端 96.62 s（23.3×），单张 RTX 5090 在 29.1 GiB 内跑完整 33B 模型完成 6.6 s 请求（126.7 s）；MXFP8 把骨干权重从 66 GB 压到 47.6 GB（adaLN 权重留主机内存时单卡 21.6 GB）。

## 研究背景与动机 (Background & Motivation)

视频生成的主流需求是"流式"：帧与声音持续输出、跟随相机、在个人硬件上快速产出。当前最强内容模型 H3（33B 扩散 Transformer，带立体声）是离线的——整段一次渲染 50 步、相机跟随差、BF16 权重 66 GB（两倍于 RTX 5090 的 32 GB）。社区方案各缺一角：能上单卡的仍是离线渲染；能流式的要么保留重权重只能预览、要么需要 8 张数据中心卡；单卡流式系统又基于小模型、没有 H3 的画质与声音。论文问：是否存在一条训练配方，让 H3 在 RTX 5090 上边流式生成音画边达到实用速度，且加速技术被"训进"配方？

## 核心方法与创新点 (Methodology & Innovations)

1. **七阶段流水线**（33B 基座全程冻结，只训 LoRA 等小 adapter）：Stage 1 相机适配（PRoPE 参数无关位置编码把相机姿态印到 token，H3 数据 56k clip 上从像素恢复相机轨迹做监督，Depth Anything 3 + BA，重投影误差中位 1.01 px）；Stage 2 块因果分块（5 video latent≈0.7 s/chunk，chunk k 只读文本、首帧、前 5 个干净 chunk 与自身；音频 chunk 提前 300 ms 结束避开编码器 290 ms 前瞻）；Stage 3 RoLA 稀疏注意力（历史 64-token 块经 mean-pooled 打分保留 top≈10%，rank-128 低秩分支总结全部可见 token 经门控相加；音频 query 与前两个视频 chunk 保持稠密）；Stage 4 一致性蒸馏 30→4 步；Stage 5 自回归 self-forcing + DMD 分布匹配、**MXFP8 量化感知训练自此开启**；Stage 6 denoiser+writer 分工；Stage 7 混合长度 rollout（0/6/12/19 s）训练到 20 s（3 倍训练 clip 长度）。
2. **加速技术的"可学习性时机"**（本文核心论点）：稀疏注意力必须在多步模型（30 步）上先教——4 步调度每步从 σ≥0.8 重噪出发，内容埋在噪声里，selector 无从学习（SparkDiffusion 等前期工作撞过同一堵墙）；MXFP8 QAT 必须在模型自己的 rollout 上教——因为那才是要发货的模型，让它学会容忍自己舍入误差在自家 rollout 上的累积。
3. **数据-自举闭环**：SparkStreamer-Data 56k clip 全部由 H3 自己生成（16 场景族 × 8 相机模式等比例配额），相机标签从生成像素恢复；45.8% clip 匹配请求模式——标签跟像素走而非跟指令走。
4. **推理引擎**：vLLM-Omni 上构建，block-sparse attention kernel 遵循学到的 top-10% 路由，文本/首帧行 KV 每请求只算一次，视频边生成边解码；RTX 5090 走原生 MXFP8、H200 走 FP8 路径；4 卡无 NVLink 张量并行。

## 实验设计与结果 (Experiments & Results)

- **速度**：4×H200 上 20 s（481 帧）rollout latent 生成 33.0 s（14.6 fps），22.0× 于原生 H3 同片段双向 50 步；4×RTX 5090 上 Stage-5 模型端到端 96.62 s，23.3× 于 50 步原生 H3（2,250 s），每 chunk 成本恒定；单张 RTX 5090 跑 6.6 s（158 帧）请求 126.7 s、峰值 29.1 GiB。
- **注意力占比**：随窗口填满，注意力占 profile 从最初 3 chunk 的 7.4% 升到稳态 38.6%——稀疏化省在刀刃上。
- **质量**：HelixBench 与 VBench-I2V 上 32 条held-out 20 s rollout，从首个 6.6 s 窗口到最后一个窗口画质/音质仅轻微下降，无冻结或循环。
- **存储**：MXFP8 权重 66→47.6 GB；adaLN 权重留主机内存时单卡占用 21.6 GB。

## 局限性与未来展望 (Limitations & Future Work)

- RTX 5090 计时用的是 Stage-5 模型（随机 RoLA 权重、无 writer adapter），release candidate 尚未在这些卡上计时；20 s 单卡生成尚未实现（单卡仅演示 6.6 s 请求）。
- 相机跟随依赖 PRoPE + LoRA，H3 本身对相机指令跟随弱（45.8% 匹配），数据集的相机标签继承这一偏差。
- QAT 数字主要报告存储与速度收益，量化对音画质量的独立消融（相对 FP8/FP16 基线）在摘要级数字中不完整；稀疏+量化联合训练与质量损失的归因需细读附录。
- 未来方向：消费卡实时交互式流式生成。

## 学术启发 (Takeaways for My Research)

1. **"什么时候教"与"教什么"同等重要**：稀疏化要在多步教师上教（噪声可学），量化要在自己的 rollout 上教（ shipped model 的自容忍）——这条"可学习性时机"原则可直接移植到 LLM 的 KV 稀疏化与低比特 rollout 训练。
2. **加速即发布**：发布权重=训练后权重（native MXFP8），避免"训练 FP16→转换量化→精度掉"的两段式损耗，这是 QAT 的正确定位。
3. **自举数据闭环**：教师模型生成数据+从像素恢复监督标签（相机轨迹），绕开真实世界标注稀缺，对机器人/视频领域的压缩-蒸馏联合训练有借鉴意义。
4. 复现切入点：MXFP8（E4M3 权重+激活、block size 32）QAT 可用小扩散模型或 LLM 的 few-step 蒸馏场景复现"自 rollout 上量化"的训练稳定性收益。
