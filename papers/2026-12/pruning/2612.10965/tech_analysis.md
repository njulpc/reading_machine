# Unlocking Native Fine-Grained Controllability for Token-Efficient Reasoning in LLMs and MLLMs

- **arXiv ID**: 2612.10965
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.CL（推理 token 效率 / 细粒度可控性）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 为 LLM/MLLM 的原生思考过程解锁细粒度可控性：在前缀中预插入推理终止边界作为显式控制目标，按需调节思考深度，避免过度思考或思考不足。
- **一句话总结**: 免训练方法在 13 个模型配置 × 8 基准上比原生思考最多省 77.6% token，平均相对减少 32.9%（文本）/35.4%（多模态），精度反升 2.3/0.4 点；与 SmartThinker、ATTNPO 等高效推理 RL 结合后，effort-diverse rollout 采样再提 AIME24/25 平均 1.7 点且 token 更少；代码已开源。

## 研究背景与动机 (Background & Motivation)

- CoT 推理增强 LLM/MLLM 能力，但推理难度跨任务、跨阶段变化，需要自适应思考深度；预设粗粒度模式灵活性差，易过度/不足思考。
- 提示类方法（预算指令、模式前缀、难度感知步级引导）与早退/反思抑制类方法各有限制。
- 直接 token 预算控制（Concise CoT、ThinkSwitcher、DiffAdapt、TALE）仍是粗粒度。

## 核心方法与创新点 (Methodology & Innovations)

1. **预插入终止边界**: 把推理终止边界写入前缀作显式控制目标（图 1），实现原生细粒度控制。
2. **免训练即插即用**: 推理时方法，跨 13 配置 × 8 基准（数学、科学、代码、多模态）。
3. **effort-diverse rollout 采样**: 与高效推理 RL（SmartThinker、ATTNPO）集成，提升采样多样性。

## 实验设计与结果 (Experiments & Results)

- **主数字**: 最多 −77.6% token；平均 −32.9%（文本）/−35.4%（多模态）；精度 +2.3/+0.4 点。
- **RL 集成**: effort-diverse rollout 使 AIME24/25 平均 +1.7 点，token 更少。

## 局限性与未来展望 (Limitations & Future Work)

- 77.6% 是上限数字，平均 32.9%/35.4% 才是典型收益；任务难度分布影响实际节省。
- 终止边界的前缀注入对模型原生格式敏感，跨模型家族适配成本未量化。
- 细粒度控制的理论刻画（为何前缀边界等价于深度控制）依赖经验证据。

## 学术启发 (Takeaways for My Research)

1. **"前缀即控制器"**: 免训练可控性的新载体——与 prompt 工程不同，预插入结构化边界可精细操控生成过程，为 KV 预算控制、早退策略提供新接口。
2. **token 效率与精度正相关**: 平均省 1/3 token 还提精度，说明"过度思考"是真实浪费；评估压缩方法时应检查"是否同时改善效率与质量"。
3. 对 Qwen3 复现的启示：Qwen3 原生支持思考/非思考模式，该方法或可在 Qwen3-0.6B 上低成本验证 token 节省。
