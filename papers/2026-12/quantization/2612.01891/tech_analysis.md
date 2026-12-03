# TranscribePsy-250M: Pareto-Optimal Multilingual Speech Recognition for On-Device Use

## 核心速览

- **研究主题**：端上多语言语音识别（ASR）的压缩-蒸馏-部署全链路——结构剪枝初始化 + 知识蒸馏 + CAFE 特征蒸馏训练 254M 学生模型，并发布 8-bit GGUF 与 6-bit  palettized Core ML 两种端上构建。
- **一句话总结**：从 Parakeet-TDT-0.6B-v3（627M）结构剪枝初始化、在 564k 小时语音上蒸馏训练的 TranscribePsy-250M-EU 在 Open ASR Leaderboard 16 个测试集达 WER 8.02、MLS 8 语言 6.58、Common Voice v25 24 语言 21.56，全面领先同规模模型（MLS 上超过 3–6 倍大的 Whisper-medium/Qwen3-ASR-0.6B/omniASR-CTC-1B）；EU-sub 在 Leaderboard 上 6 语言平均 WER 6.52、刷新官方榜单 WER-参数量 Pareto 前沿；六款手机上 GGUF 构建 RTF 0.026–0.075，ANE 上 Core ML 最高 403× 实时速度。

## 研究背景与动机 (Background & Motivation)

多语言 ASR 靠大模型与大数据推进（Whisper、Parakeet-TDT、OWSM、omniASR、Qwen3-ASR），但语音笔记、听写、会议记录等场景含隐私内容且网络不稳，必须在端上运行。手机算力内存有限且与多应用共享，NPU（如 Apple ANE）可数倍加速但要求固定输入形状与专用格式（Core ML）。开放模型家族的小成员上机后精度损失明显：MLS 8 语言上 Whisper-small 11.51 vs Whisper-medium 7.76。蒸馏是弥合差距的标准手段，但多语言学生必须在英语与其他语言间平衡——作者此前 CAFE 工作发现特征蒸馏更新共享编码器会降非英语 WER 但升英语 WER。

## 核心方法与创新点 (Methodology & Innovations)

1. **三阶段训练流水线**：(1) 结构剪枝初始化——从教师 Parakeet-TDT-0.6B-v3（24 层、d=1024、627M）剪出 FastConformer-TDT 学生（24 层、d=640、253.95M），训练从教师表示出发而非随机权重；(2) 蒸馏——监督 transducer 损失 + logit 蒸馏 L = L_sup + λ_logit·L_logit，λ_logit=5、温度 τ=2，对 token 与 duration 双输出求和；(3) CAFE 特征蒸馏（仅 EU 版）——基于 CKA 的特征损失只施加在语言路由的残差 bottleneck adapter（rank 64，插在编码器 {3,7,11,15,19,23} 层，共 0.50M 参数），避免共享编码器被特征损失带偏；语言门（0.50M，读第 11 层输出+attentive statistics pooling 预测是否非英语）使 Leaderboard 均值 8.02→8.07。
2. **训练配方**：350k 步、48 张 H100、AdamW + Noam 调度（峰值 lr≈1.2e-3，10k warmup，梯度累积 3），每 6k 步存 checkpoint，发布权重为最后 7 个 checkpoint 平均（改 5/10 个只变动 8.02–8.06）。
3. **端上构建**：GGUF Q8_0（llama.cpp 生态，CPU）；Core ML 6-bit palettized（ANE，编码器+批处理解码器全部上 NPU）；Mel 前端有界内存设计。
4. **长音频策略**：滑窗+重叠（25% 重叠可消除大部分边界损失）。

## 实验设计与结果 (Experiments & Results)

- **精度**：EU 版 WER——Leaderboard 16 测试集 8.02、MLS 8 语言 6.58、Common Voice v25 24 语言 21.56；EU-sub 降至 7.50/5.87；CAFE 使 Leaderboard 从 8.55 降到 8.02；EU-sub 以 0.25B 参数居官方榜单（2026-10-26 版）多语言 Pareto 前沿最小型号，6 语言平均 6.52。MLS 上低于 3–6 倍大的模型（Whisper-medium 7.76、omniASR-CTC-1B v2 7.71 等）。
- **端上性能**：六款 Android/iOS 手机 GGUF 构建 RTF 0.026–0.075，时延与内存均低于全部六个对照 8-bit 系统；ANE 上 EU-coreml 最高 403× 实时；EU-sub-coreml 212 MB（vs SOTA Core ML 构建 Voz 的 488.8 MB），RTF 比 Voz 低 1.22–1.33×（10–20 s 单句）与 1.42–1.48×（583 s CORAAL 对话录音），每项推理指标全面更优。
- **消融**：CAFE adapter 有无（8.55→8.02）；语言门（+0.05）；checkpoint 平均数量（8.02–8.06 间微动）。

## 局限性与未来展望 (Limitations & Future Work)

- 覆盖语言限于欧洲 25 语言（EU）/8 语言（sub），低资源与非欧洲语言未涉及；Common Voice 上 21.56 的绝对 WER 仍高。
- 教师-学生同架构家族（Conformer-TDT），跨架构蒸馏（如 LLM-based ASR 教师）未验证；CAFE 增益依赖语言路由 adapter 的设计空间。
- 端上评测限于自家 qvac-fabric-speech.cpp 引擎与苹果生态；未报告量化感知训练（QAT）——Q8_0 与 6-bit palettized 均为训练后构建，量化损失数字未单独披露。
- 训练成本极高（48×H100×350k 步），个人研究者难以复现完整训练，但初始化+蒸馏流程本身可缩小规模复现。

## 学术启发 (Takeaways for My Research)

1. **"剪枝初始化 + 蒸馏"组合拳是大小模型压缩的实用范式**：结构剪枝让训练从教师表示出发，比 scratch 学生收敛更快、上限更高（与 2612.04208 的 scratch-vs-prune 对照呼应，这里蒸馏预算下剪枝路线胜出）。
2. **CAFE 的"损失限定在 adapter"思想可泛化**：任何"对共享部分施加辅助损失会伤害主任务"的蒸馏场景，都可以用轻量旁路模块把损失隔离开——对 LLM 多语言/多任务蒸馏直接适用。
3. **端到端部署指标闭环**：精度榜单（Pareto 前沿）+ 六款手机 RTF/时延/内存 + ANE 倍速，三层证据让"端上可用"claim 完整——做量化论文应对标这种全链路报告。
4. 复现切入点：Q8_0 GGUF 等价于 per-block 对称 8-bit 权重量化，可用 llama.cpp/gguf 工具链在小模型上复现 palettized 6-bit 的 WER 影响分析思路。
