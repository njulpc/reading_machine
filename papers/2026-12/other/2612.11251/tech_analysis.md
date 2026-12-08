# Cross-Token Linear Adapter Modules for Efficient Text-to-Image Finetuning of Diffusion Transformers

- **arXiv ID**: 2612.11251
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.CV（DiT 参数高效微调 / 跨 token 线性适配器）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: Cross-Token Linear Adapter Modules（CLAM）：DiT 文本到图像微调的即插即用适配器，以 Gated Delta Rule 更新的线性注意力记忆做顺序适配。
- **一句话总结**: PixArt-α 全微调暴露 >600M 可训练参数，多数从业者负担不起；CLAM 以精简 gated delta 块构建顺序适配器，仅训练骨干 0.77% 参数，在五个数据集（各三次训练）上 FID 与 CLIP Score 同时优于九个参数高效基线与全微调；渐进校正引导（PCG）通过模型固定输出头读取后期块、零参数加校正指导，使 CLAM 在 12 采样步超过全微调 20 步的 FID——去噪步数 −40%。

## 研究背景与动机 (Background & Motivation)

- DiT 重新定义 T2I，但 DiT 的参数高效微调研究有限，更别说超过全微调；PixArt-α/SANA/Flux 降低了预训练成本，但全微调的 600M+ 参数跨域重复仍昂贵。
- 前身：顺序适配器（GLUE 上差全微调 0.4%、+3.6% 参数/任务）；中间块监督类似深监督，但参数预算下不简单——输出头读各后期块的噪声估计但保持固定，误差在嵌入与适配器中校正而非读出端。

## 核心方法与创新点 (Methodology & Innovations)

1. **CLAM 适配器（贡献 1）**: 顺序适配器 + 线性注意力记忆（Gated Delta Rule 更新），即插即用。
2. **渐进校正引导 PCG（贡献 2）**: 跨深度校正指导，经固定输出头读后期块，零额外参数。
3. **跨 token 记忆**: 线性注意力提供跨 token 上下文（对比 LoRA 的逐 token 线性）。
4. **超全微调**: 0.77% 参数下 FID/CLIP 双赢。

## 实验设计与结果 (Experiments & Results)

- **主结果**: 五数据集 × 三训练，FID 与 CLIP 最佳（九个基线+全微调）。
- **步数**: 12 步超全微调 20 步 FID（−40% 去噪步）。
- **参数**: 0.77% 骨干参数。

## 局限性与未来展望 (Limitations & Future Work)

- 限于 T2I 微调；视频 DiT 与指令微调待验。
- PCG 的"固定输出头"假设跨架构稳定性未测试。
- gated delta 块的超参（记忆维度）敏感性未报告。

## 学术启发 (Takeaways for My Research)

1. **"超全微调"的参数高效路线存在**: 0.77% 参数+FID/CLIP 双赢+步数 −40%，三连优势说明 DiT 微调的冗余主要在适配机制而非参数量。
2. **PCG 的"固定头读后期块"**是零参数深度监督，机制上避免读出端过拟合——对蒸馏（读中间层）有借鉴。
3. 线性注意力记忆作为适配器内部状态，连接了线性注意架构（GDN）与 PEFT 两个热点。
