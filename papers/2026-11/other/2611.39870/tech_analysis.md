# MobileLLM-R2: Advancing On-Device Language Models from Reasoning to Agents

- **arXiv ID**：2611.39870
- **论文标题**：MobileLLM-R2: Advancing On-Device Language Models from Reasoning to Agents
- **作者**：Zhao、Chang、Liu 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-11-29 16:55:26 UTC，即北京时间 2026-11-30 00:55:26
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2611.39870

## 1. 核心速览

- **研究主题**：端侧小型 agentic 语言模型的端到端训练配方（含权重与 KV cache 量化部署）
- **一句话总结**：2.5B 模型仅用 1.2T 预训练 token 即在 AIME'24/LiveCodeBench/SWE-Bench Verified 等评测中超过所有 7.3B 以下受测模型，SWE-Bench Verified 领先 15.3 个百分点；量化后在 Apple M4 Max 上 32K 上下文仅需 3.0 GiB 推理显存。

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：端侧小型 agentic 语言模型的端到端训练配方（含权重与 KV cache 量化部署）。论文摘要要点如下：

> Recent advances in agentic models are expanding the role of language models from reasoning and responding to interacting with applications and acting on behalf of users. Bringing this transition to on-device intelligence requires developing reliable agentic ca……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 递归优化预训练/mid-training 数据配比（influence-based 选择 + 性能反馈）
2. 引入合成跨域 bridge 数据缓解能力竞争
3. 用 sampling lift 作为后训练潜力的早期指标并构建 readiness predictor
4. 后训练联合监督单轮 deliberation 与多轮 agentic 交互
5. SFT 阶段做结构与轨迹分布对齐，改进 chat protocol 适配与教师改写以提升 on-policy 蒸馏

## 4. 实验设计与结果 (Experiments & Results)

- 2.5B 参数 1.2T token，AIME'24 59.4%、LiveCodeBench 47.3%、SWE-Bench Verified 30.9%，优于 OLMo-3-7B-Instruct（7.3B、5.9T token）
- 预训练 token 约为 Qwen3-1.7B 的 1/30
- 量化后 M4 Max 上 32K 上下文推理显存仅 3.0 GiB
- 去重移除 11.6% pool token；13-gram 去污移除 2.3M 文档（0.4% token）

## 5. 局限性与未来展望 (Limitations & Future Work)

- 2.5B 仍偏大，未给 1B 以下结果
- agentic 能力评估集中在六个基准
- 量化仅用于部署展示，未研究量化对 agentic 能力的损失
- 完整训练配方成本高，学术环境难复现

## 6. 学术启发 (Takeaways for My Research)

1. 小模型 agentic 能力在预训练阶段基本定型，后训练只是锐化
2. 数据配比递归优化与 readiness predictor 值得借鉴
3. 端侧部署应联合考虑权重量化与 KV cache 量化
