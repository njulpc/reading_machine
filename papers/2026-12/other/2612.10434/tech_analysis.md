# End-Edge-Cloud Split Computing for LLMs, VLMs, VLAs, and Agentic AI: Systems, Orchestration, Challenges, and Emerging Directions

- **arXiv ID**: 2612.10434
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.DC（端边云 split computing 综述）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 端-边-云 split computing 在 LLM、VLM、VLA 与 agentic AI 上的系统、编排、挑战与方向的综述。
- **一句话总结**: 综述跨四类工作负载的分布式执行：LLM 自回归生成的跨步依赖与持久 KV 状态（投机解码支持异模型协作）；VLM 模块化视觉编码器+语言骨干支持感知/推理解耦与任务相关视觉表示通信（非原始观察）；VLA 语义理解与动作生成分层、与物理系统执行协调；EmbodiedIntentBench 显示更高感知召回未必转化为更高任务完成率（计算/通信/观察机会受限时）；三个互补决策：在哪执行、是否需进一步计算、如何通信；跨层自适应协同设计（计算放置、信息表示、状态管理、执行协调）。

## 研究背景与动机 (Background & Motivation)

- LLM/VLM/VLA 部署改变计算需求格局；工作负载异构且受严格内存/能耗/通信/时延约束。
- 端边云连续体在邻近性、硬件能力、资源可用性、通信成本上差异巨大。
- 早期 cloudlet 卸载与协作 DNN 系统确立三决策框架；自回归特性带来重复跨层依赖与增长推理状态。

## 核心方法与创新点 (Methodology & Innovations)

1. **四层负载覆盖**: LLM（5 节级内容）、VLM（模块化分解与流水线调度、任务导向表示选择与编码、渐进与意图条件通信）、VLA、agentic AI（任务分解、动态委托、分布式记忆/上下文/工具）。
2. **三决策框架**: 计算放置、继续计算必要性、通信表示。
3. **跨层协同设计**: 放置×表示×状态×协调的联合优化。
4. **实证警示**: EmbodiedIntentBench 的感知-任务非单调关系。

## 实验设计与结果 (Experiments & Results)

- 综述性贡献：系统分类与挑战图谱；VLM 通信任务相关表示（非原始像素）是核心原则。

## 局限性与未来展望 (Limitations & Future Work)

- 综述无统一基准；各章节的定量对比分散。
- VLA/agentic 的实时协调协议尚未标准化。
- 安全与隐私在连续体上的端到端模型缺失。

## 学术启发 (Takeaways for My Research)

1. **"通信表示选择"是 split computing 的核心压缩问题**: 传任务相关表示而非原始观察——与提示压缩（08622）、KV 通信（08683）同属"表示即通信"范式。
2. **感知召回≠任务完成率**: 压缩/卸载的目标函数应对齐最终任务，而非中间指标——对所有压缩评估都是元教训。
3. 三决策框架（在哪算/是否算/怎么传）可作为 agentic 系统压缩的设计检查清单。
