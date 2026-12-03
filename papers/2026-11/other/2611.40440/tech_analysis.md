# CITE: Complementary and Irreplaceable Temporal Evidence for Keyframe Selection

- **arXiv ID**：2611.40440
- **论文标题**：CITE: Complementary and Irreplaceable Temporal Evidence for Keyframe Selection
- **作者**：Araia、Alansari、Michael 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-11-30 04:56:09 UTC，即北京时间 2026-11-30 12:56:09
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2611.40440

## 1. 核心速览

- **研究主题**：RVOS 的训练-free 关键帧选择（互补与不可替代时间证据保留）
- **一句话总结**：CITE 把表达式分解为语义/运动因子，用冻结视觉-语言特征逐帧估计支持度，贪心选 5 帧互补证据集，不改下游模型即提升多 backbone 的 RVOS 基准。

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：RVOS 的训练-free 关键帧选择（互补与不可替代时间证据保留）。论文摘要要点如下：

> Pixel-grounded video-language models enable referring video object segmentation (RVOS), but dense-frame inference is costly, so most systems reason from sparse frames. Existing samplers emphasize uniform coverage or global query-frame relevance and may miss br……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 表达式分解为查询因子集 {(a_m, g_m)}
2. 用冻结视觉-语言特征与轻量时间线索逐帧估计因子支持度 e_m(t)
3. 效用函数 = 相关度 u_rel + 因子不可替代性 u_ind（frame 是否进入 Top2）
4. 峰值按时间半径 r 扩展为候选集；贪心选择平衡因子覆盖、证据唯一性与时空多样性
5. 训练-free、即插即用

## 4. 实验设计与结果 (Experiments & Results)

- K=5 帧最小推理预算
- 在 Ref-DAVIS17、MeViS val u、Ref-YouTube-VOS 上跨多个 pixel-grounded backbone（含 Sa2VA-4B）提升 J&F
- 对稀疏或短暂判别线索的表达式增益最大
- 代码开源

## 5. 局限性与未来展望 (Limitations & Future Work)

- 需要完整时间连续性时失效
- 因子分解依赖冻结特征质量
- K=5 固定预算未做自适应
- 只覆盖 RVOS，未验证视频 QA

## 6. 学术启发 (Takeaways for My Research)

1. 帧选择应按“因子覆盖+不可替代性”而非全局相关性
2. 近重复帧的冗余要在集合级打分
3. 训练-free 选择器可以跨 backbone 复用
