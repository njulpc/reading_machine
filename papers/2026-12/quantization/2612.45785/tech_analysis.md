# BaseQuant: High-Fidelity Quantisation for Local LLM Inference

- **arXiv ID**: 2612.45785
- **v1 提交日期**: 2026-12-29（cs.CL 主分类，交叉 cs.AI、cs.LG）
- **分析级别**: 精读（quantization）
- **证据边界**: 基于 arXiv 官方 HTML 全文分析；大量相对百分比数字（如"KL divergence is __ lower"）为行内公式渲染、纯文本抽取缺失，以下只引用正文明确写出的数字与事实，缺失处如实标注。

## 核心速览

- **研究主题**: 面向本地 LLM 推理（llama.cpp / Apple Silicon BaseRT）的高保真量化产品化方法——在给定文件大小下让量化模型与 BF16 原模型的 next-token 分布尽可能接近（KL 散度最小）。
- **一句话总结**: BaseQuant 把逐张量混合格式（K-quants/i-quants）、imatrix 校准感知取整与 GPTQ、以及匹配真实部署分布（agentic 工具调用、推理链、代码、数学、多语言）的校准数据组合起来，发布的 7 个 Medium 尺寸模型（dense 与 MoE，从 0.65B-active MoE 到 140 GB 文件）全部比同尺寸参考量化（Unsloth / Aleph Alpha）更接近 BF16，其中 Bienenelfe-Mini 的 KL 散度约为 Aleph Alpha 自家量化的 1/3，Gemma 4 E4B-it 在 140 个 prompt 中的 139 个上更接近原模型。

## 研究背景与动机

- 24 GB 显存的笔记本能装下 4–5 bit 的 27B 模型但装不下 BF16（27B dense 需 54 GB、35B MoE 需 70 GB）；且解码受显存带宽约束，每 token 都要读全部活跃权重，4–5 bit 下模型不仅装得下还快约 3 倍。
- benchmark 分数会掩盖量化损失：两个 benchmark 同分的量化模型可在大量单条答案上与原模型不一致；**agentic 场景进一步放大偏差**——每次调用都以上次输出为条件，逐步小偏差累积成任务级大偏差。因此目标函数定义为保真度：在模型实际会看到的输入上，next-token 分布与全精度模型的 KL 散度。

## 核心方法与创新点

- **逐张量混合格式**：不为整个模型选一种格式，而是按张量选——主体参数（FFN 权重/路由专家）用 3–5 bit（IQ4_XS、Q4_K、Q5_0 等），小而敏感的张量（MoE 的注意力投影、共享专家、循环状态参数）保持 8 bit 或 BF16；格式还随深度变化：Qwen3.8-27B Medium 的 65 个 ffn_gate 中 47 个用 IQ4_XS、18 个用 Q5_K。
- **校准感知取整**：GGUF 用 llama.cpp 的 importance matrix（imatrix，按校准文本上通道激活强度加权取整误差）；.base bundle 额外可用 GPTQ——Gemma 4 E4B-it 中 [公式缺失] 比例的权重经 GPTQ 取整。
- **代表性校准数据**：imatrix、GPTQ 与格式选择都最小化校准数据上的误差，因此校准分布决定量化模型拟合哪里。本地模型经 chat template 运行、常开推理，agentic 使用还有 tool schema/调用/结果，代码、数学、长文档、多语言各激活不同通道与（MoE 的）不同专家——校准数据覆盖上述混合，且**评测数据全部 held-out**。
- **双格式发布**：GGUF（纯 llama.cpp 格式，可直接替换用户现有量化）与 .base（BaseRT 原生，含视觉塔与 MTP 投机解码头，不受 llama.cpp 格式限制、可存 GPTQ per-group 权重；Apple M4 Max 上 Bienenelfe-Mini bundle 比同尺寸 GGUF 在 llama.cpp 中运行更快，具体倍数为行内公式缺失）。

## 实验设计与结果

- **设置**：每个 Medium 构建与同尺寸参考量化对比——六个模型对 Unsloth、Bienenelfe-Mini 对 Aleph Alpha 自家 Q4_K_M；指标为沿同一文本 BF16 模型 P 与量化模型 Q 的 next-token 分布平均 KL 散度；GGUF 在 llama.cpp 打分、.base 在 BaseRT 打分。Qwen3.8-27B 与 Gemma 4 E4B-it 用 7 个公开数据集的 140 个 prompt（含 OpenHands、SWE-agent 的 agent 轨迹，BF16 模型续写 512 token）；后续模型用 10 类共 58 个 held-out prompt（agentic coding、chat、code、long context、maths、multilingual、prose、research、science、tool use），每模型约 30,000 token。
- **结果（Table 1 + Figure 1；摘要明确给出的百分比）**：7 个模型（Qwen3.8-27B 16.4 GB、Gemma 4 E4B-it 5.0 GB、Bienenelfe-Mini 8.2 GB、Qwen4-35B-A3B 49.0 GB、Qwen3.8-Flash-Next 140.3 GB、Gemma 4 26B-A4B-it 16.9 GB、Qwen3.6-35B-A3B 22.1 GB）的 Medium 构建 KL 散度全部低于同尺寸参考。
- **增益最大者在最小模型（摘要数字）**：Medium 尺寸下 KL 散度对 Gemma 4 E4B-it 降低 81%、对 Bienenelfe-Mini 降低 69%、对 Qwen4-35B-A3B 与 Qwen3.8-27B 降低 15%；139/140 个 prompt 上更接近 BF16；Bienenelfe-Mini 在 10 个类别全部更接近约 3 倍。
- **正文补充**：Qwen3.8-27B 在 agent 与 function-calling prompt 上的相对优势大于 held-out tool-call turns；对大 MoE（Unsloth 动态 GGUF 已做敏感张量保护）增益收窄，且 Qwen3.6-35B-A3B 在 maths 与 research 类别反而更远——论文如实报告。

## 局限性与未来展望

- 论文未提供独立的下游 benchmark（MMLU、GSM8K 等）精度对比，只有 KL 散度与 top-1 一致率；KL 更低不必然等于所有任务更好（Qwen3.6-35B-A3B 的 maths/research 反例已在文中出现）。
- 评测 prompt 规模较小（58–140 条），统计功效有限；KL 的逐 prompt 配对差异未给置信区间。
- 增益依赖部署分布匹配：模型用于与校准混合差异大的场景（如特定垂直领域）时，imatrix/GPTQ 的校准优势可能减弱，论文未做分布偏移压力测试。
- 结论部分称同尺寸下"最高 [公式缺失]"的 KL 改善；未来方向未明示，隐含方向是把 fidelity-first 流程扩展到更多模型尺寸档位与细粒度格式搜索。

## 学术启发

- **fidelity（KL 到原模型）作为本地/agentic 部署的一等指标**有充分动机（误差多步复利），与同日 FLASHLight 的"验证器对齐"、码本选择论文的"NLL 优于张量误差"构成同向证据链：面向下游行为的校准目标普遍优于重建目标。
- **校准数据分布工程**是低成本高收益项：覆盖 chat template、工具调用、代码/数学/多语言混合，比单纯改进量化算法更直接地决定部署质量。
- 混合格式随深度变化（同一层类型内 47/18 分配两种格式）说明逐张量敏感度差异大到值得细粒度格式搜索，这对任何"统一 bit-width"流程都是可借鉴的后处理步骤。
