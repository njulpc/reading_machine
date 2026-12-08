# Throughput optimal batching of tokens for LLM Inference

- **arXiv ID**: 2612.08824
- **提交日期**: 2026-12-05（v1，abs 页 Submission history）
- **主分类**: cs.LG（LLM 推理调度 / 吞吐最优批处理）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: LLM 推理的吞吐最优 token 批调度：在支持 prefill/decode 混合批（vLLM V1）的引擎上构造混合批次，最大化吞吐。
- **一句话总结**: 本文在"GPU 迭代"抽象下形式化吞吐最优批调度，对比 SARATHI（chunked-prefill + decode-maximal）、Splitwise/DistServe（prefill/decode 分离）、QoS 感知动态批、MoE 分层 prefill 等路线，指出现有调度器要么需 GPU 微架构知识（GeMM/GeMV 行为、tiling 效率），要么把执行时间建模为 token 总数函数而不分 prefill/decode；实验观察最高 50% 吞吐增益（对所评估负载与模型）。

## 研究背景与动机 (Background & Motivation)

- LLM 推理分 prefill 与 decode 两阶段；TGIS、vLLM、ORCA 用动态连续批/迭代级批提升响应性与 GPU 利用率；PagedAttention 增量分配 KV block。
- 吞吐最优调度需要精确的 GPU 执行模型：[13] 用微架构特征（GeMM/GeMV、tiling）推导；[14] 建立 broad 类 work-conserving 调度器的吞吐最优性；[15] 形式化为带内生内存增长、线性迭代时间与 KV cache 约束的多阶段在线调度。
- 缺口：执行模型要么过度依赖微架构知识，要么忽略 prefill/decode 结构差异。

## 核心方法与创新点 (Methodology & Innovations)

1. **GPU 迭代抽象**: 将推理引擎（tokenizer→vLLM core→detokenizer；等待队列、运行队列、KV cache 管理器、调度器）抽象为迭代调度问题。
2. **混合批构造**: 对支持 prefill/decode token 混合的引擎，构造混合批次。
3. **吞吐最优分析**: 在统一框架下推导吞吐最优调度策略。

## 实验设计与结果 (Experiments & Results)

- **核心数字**: 对所评估负载与模型，吞吐较基线调度最高 +50%。
- **覆盖**: 多负载、多模型。

## 局限性与未来展望 (Limitations & Future Work)

- 50% 增益依赖具体负载与模型组合，普适性受执行模型精度限制。
- 与分层 prefill（MoE）等新范式的组合未展开。
- 理论最优与实际引擎约束（KV block 碎片、抢占）的间隙未量化。

## 学术启发 (Takeaways for My Research)

1. **调度是"免费压缩"**: 不改模型、不改精度，纯调度即可 +50% 吞吐——任何压缩方案的总收益评估都应与调度基线对比。
2. **prefill/decode 结构差异**必须进执行模型，否则吞吐估计失真。
3. 与 11281 的结论互补：部署效率=压缩×调度×内核三因子的乘积。
