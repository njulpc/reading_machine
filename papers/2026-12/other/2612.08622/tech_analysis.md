# DAPC: Efficient Prompt Compression with Debiased Attention for Long-Context Transformer Inference

- **arXiv ID**: 2612.08622
- **提交日期**: 2026-12-05（v1，abs 页 Submission history）
- **主分类**: cs.CL（提示压缩 / 注意力去偏）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 长上下文推理的提示压缩：注意力分数作免训练 token 选择代理时存在位置偏置与结构性偏置，DAPC 去偏后选择。
- **一句话总结**: DAPC 第二组件 Anchor2Span（A2S）把高分 token 作近似短语边界扩展为候选 span，粒度从 token 升至短语；LongBench 三因子方差分析显示位置与 token 相关成分共解释约 80% 注意力变异；附录覆盖受控观察（DenseNeedle 构造）、失败模式（B.3）、跨骨干泛化（B.6）与端到端效率估计（B.7）。

## 研究背景与动机 (Background & Motivation)

- Transformer 注意力平方复杂度使长上下文延迟与内存开销高昂；免训练方法用内部注意力分数作 token 选择代理，尤其有吸引力。
- 但注意力分数偏向位置靠前 token与结构偏好/内容无关 token（标点、分隔符、massive-activation token）。
- 若不加去偏，压缩选择系统性偏离内容重要性。

## 核心方法与创新点 (Methodology & Innovations)

1. **去偏注意力选择**: 位置与 token 相关变异分解（约 80% 解释力），去偏后选 token。
2. **Anchor2Span（A2S）**: 高分 token 作近似短语边界，扩展为候选 span；spaCy 短语提取（B.4）。
3. **受控观察协议**: DenseNeedle 构造（B.1）隔离变量。
4. **负责任的边界讨论**: 信息损失与负责任使用（A.4）；黑盒部署与本地预处理（A.3）。

## 实验设计与结果 (Experiments & Results)

- **主实验**: LongBench 整体对比（RQ1），细节见 D.1 单文档 QA。
- **诊断**: 位置+token 成分 ≈80% 注意力变异；失败模式分析（B.3）；跨骨干泛化（B.6）。
- **效率**: 端到端效率估计（B.7）。

## 局限性与未来展望 (Limitations & Future Work)

- 去偏是否引入新的系统性偏差（如对低频内容的过保留）未讨论。
- 与 KV cache 压缩的边界（A.2）划清了适用面，但二者联合优化未做。
- 多轮对话的查询依赖（A.1）是开放问题。

## 学术启发 (Takeaways for My Research)

1. **"注意力≠重要性"的量化口径**: 80% 变异来自位置+token 成分是强有力的去偏依据——任何用注意力做选择的压缩方法都应先做此分解。
2. **token→span 的粒度提升**: A2S 说明压缩单元应是语义短语而非 token，这对提示压缩与 KV 稀疏化都适用（span 级淘汰更稳）。
3. DenseNeedle 受控构造是评估压缩方法的金标准协议，值得在复现中采用。
