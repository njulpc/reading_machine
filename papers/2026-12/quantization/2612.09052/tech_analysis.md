# Dhīr: Sovereign Compact Foundation Models Pretrained from Scratch on TPUs

- **arXiv ID**: 2612.09052
- **提交日期**: 2026-12-05（v1，abs 页 Submission history）
- **主分类**: cs.CL（大模型预训练 / 量化部署）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 完全从零（random initialization）在 TPU 上预训练主权紧凑基础模型，并以 8/4-bit GGUF 量化形态发布，面向离线/主权部署场景。
- **一句话总结**: Dhīr 系列（2B dense + 5B MoE，1.79B active）在 Google Cloud TPU v6e（孟买 asia-south1）上从零训练 6.20/6.13 万亿 token，MFU 调优至 41.4%、生产 38.0%（dense）/13.3%（MoE）；Q4_K_M 量化的 2B 模型仅为 1.29 GB 文件，在 7 个基准上与 BF16 差距约 1.5 分，以 Apache 2.0 发布 BF16、8/4-bit GGUF 与 OpenVINO 构建。

## 研究背景与动机 (Background & Motivation)

- 云端 LLM 依赖对工厂、偏远设施、战略场所或私密对话是不可接受的：数据必须离开场所，网络中断服务即停。
- 主权紧凑模型的价值在于可完全离线运行、可审计、可在本地硬件（含 CPU）上以量化形态部署，且训练基础设施（TPU）与权重均可自主掌控。
- TPU 是 Google 训练 Gemini/Gemma 的加速器；Google 之外仅少数前沿组织（含 Anthropic）使用，相关从零训练配方公开细节少，本文完整记录训练栈以复现。

## 核心方法与创新点 (Methodology & Innovations)

1. **模型规格**: Dhīr 2B 为 2.03B 参数 dense transformer；Dhīr 5B 为 5.09B 参数 MoE，每 token 激活 1.79B；均用自研 131k 词条 tokenizer。
2. **完全从零训练**: 非任何他人 checkpoint 适配；预训练语料 6.20T（2B）/6.13T（5B）token，覆盖英语、代码、数学与 10 种印度语言，约三分之二为有机文本，其余为模型生成（公开合成数据集 + 自研合成管线约占 2%）。
3. **MFU 调优**: 在 256-chip TPU v6e（Trillium）切片上将训练配方从 36.0% 调至 41.4% MFU；生产运行为 dense 38.0%、MoE 13.3%（小专家与 token 路由使矩阵单元欠载，缩小该差距留作后续工作）。
4. **弹性训练**: 两个修复将切片故障到下一步训练的时间从 777s 降到 88s；随机初始化起的每个 checkpoint 均有哈希谱系（hashed checkpoint lineage）。
5. **量化发布**: 以 GGUF Q8/Q4_K_M 与 OpenVINO 构建发布；2B Q4_K_M 为 1.29 GB。

## 实验设计与结果 (Experiments & Results)

- **量化保真度**: Q4_K_M 的 Dhīr 2B 在知识、印度语理解、翻译、数学、代码与指令遵循共 7 个基准上距 BF16 约 1.5 分。
- **训练效率**: 256-chip 切片 MFU 调优 36.0%→41.4%；生产 MFU dense 38.0%、MoE 13.3%。
- **运行数据**: 累计 132,368 + 246,544 chip-hours（两模型合计约 37.9 万 chip-hours 量级，见全文）。
- **发布**: BF16 权重、8/4-bit GGUF、OpenVINO 构建，全部 Apache License 2.0。

## 局限性与未来展望 (Limitations & Future Work)

- MoE 生产 MFU 仅 13.3%，小专家与路由导致矩阵单元欠载，效率提升是明确的后续方向。
- 4-bit 量化仍有约 1.5 分损失，更低比特（2/3-bit）下的质量与对齐行为未评估。
- 模型规模为 2B/5B 级，与前沿模型能力差距未做系统对比；安全与红队评估细节依赖发布文档。

## 学术启发 (Takeaways for My Research)

1. **主权+紧凑+量化三位一体**的工程范式：从零训练→小规模→激进量化（4-bit GGUF）→Apache 2.0 全形态发布，证明 2B 级模型可承担主权离线部署，为"小而全"模型路线提供完整账本（chip-hours、MFU、数据配比）。
2. **MFU 数据极具参考价值**: dense 38% vs MoE 13.3% 的对比量化了 MoE 在小规模下的路由欠载惩罚，对 MoE 训练系统优化是直接证据。
3. 对量化研究的启示：Q4_K_M 在 7 基准仅损 ~1.5 分，再次印证 4-bit 是"压缩-质量"性价比甜点区；同时 1.29 GB 的 2B 模型是测试极端低比特（2/3-bit、混合精度）算法的理想载体。
