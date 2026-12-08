# AI Token Economics: A Cross-Layer Cost Model for LLM Inference on GPU, Optical, and CXL Memory Infrastructure

- **arXiv ID**: 2612.10291
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.AR（推理成本模型 / 跨层经济学）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: LLM 推理的跨层成本模型：从工程（架构/系统/硬件）到生产（token 成本）、市场（token 定价）、经济（结果）的四层贯通。
- **一句话总结**: 用 DeepSeek 公开数据构建的成本模型复现 DeepSeek-V3/R1 生产部署的每 GPU 吞吐与每 token 成本（误差约 7%）；内存墙：每 token 生成需流式读取权重+KV cache，带宽与容量先于 FLOP/s 饱和；MoE、量化、GQA/MLA、prefill/decode 分离、前缀缓存等技术减少每 token 工作与字节；成本传导率（成本变化到价格的传导比例）在不完全竞争下分割买卖双方收益；每 token 成本 ≠ 每完成任务成本（n 随模型与任务变化）。

## 研究背景与动机 (Background & Motivation)

- 现有成本模型覆盖维度不一（相关工作表格：DeepSeek-AI 2024/2025、Erdil 2025、Guo 2025、Cho 2026、Yang 2026、Xu 2024、Tomich 2025、Sun 2023、Tang 2026、Park 等的覆盖勾选项）。
- 缺口：跨层（工程→经济）的统一模型，连接架构选择与 token 价格。
- 四层抽象：经济（结果）、市场（价格）、生产（成本）、工程（可改动层）。

## 核心方法与创新点 (Methodology & Innovations)

1. **四层框架**: 经济/市场/生产/工程的分层与传导率概念。
2. **生产校准**: DeepSeek-V3/R1 公开数据复现（~7% 误差）。
3. **内存墙量化**: 带宽/容量约束先于算力。
4. **技术账本**: MoE、量化、GQA/MLA、分离、前缀缓存的成本削减归因。

## 实验设计与结果 (Experiments & Results)

- **校准**: 吞吐与成本 ~7% 误差内复现 DeepSeek 生产部署。
- **传导率**: 不完全竞争下的买卖双方收益分割框架。

## 局限性与未来展望 (Limitations & Future Work)

- 校准依赖 DeepSeek 单一部署的公开数据，泛化到其他服务商待验。
- 成本传导率的经验估计缺失（框架性概念）。
- 光互连/CXL 等新内存基础设施的成本曲线未充分数据化。

## 学术启发 (Takeaways for My Research)

1. **"7% 误差复现生产部署"说明推理成本可建模**: 压缩方法的收益应翻译成"每 token 成本"接入此类模型，与工程指标（吞吐、显存）形成闭环。
2. **内存墙优先于算力**: 量化/KV 压缩的技术价值在成本模型中直接兑现为带宽与容量释放。
3. 每完成任务成本（随 n 变化）提示：评估压缩方案应按任务而非 token 计费口径比较。
