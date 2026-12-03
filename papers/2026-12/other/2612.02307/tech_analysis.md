# Compressing Gated DeltaNet States with a Shared Value Basis and an Adaptive Residual

- **arXiv ID**：2612.02307
- **论文标题**：Compressing Gated DeltaNet States with a Shared Value Basis and an Adaptive Residual
- **作者**：Krivorotov、Maximov、Merkelov 等
- **领域分类**：other（其他压缩方向）
- **v1 提交时间**：2026-12-01 17:47:16 UTC，即北京时间 2026-12-02 01:47:16
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含方法、实验与附录数字）
- **原文链接**：https://arxiv.org/abs/2612.02307

## 1. 核心速览

- **研究主题**：Gated DeltaNet 循环状态矩阵压缩：跨层跨请求共享 value 基 + 生成期自适应低秩残差（每次写至多引入一个新方向），Spectral 谱截断/Plane 单平面旋转约简
- **一句话总结**：固定模型权重下校准跨层跨请求共享的 value 基，配对生成期自适应低秩残差；Qwen3.5-2B batch 8 共享比完全自适应分解省 11.4% 常驻循环存储；INT8 打包系数达 9.17× 压缩（含基与 scale）；4K prompt 预算下 Spectral/Plane 在 RULER 低 0.09/0.26 分、LongBench 0.11 分内；Qwen3.5-4B batch 1 Plane 7.21×（RULER -0.04）；batch 64 INT8 Plane 9.49× 且近稠密解码吞吐

## 2. 研究背景与动机 (Background & Motivation)

除量化、剪枝、蒸馏外，模型压缩还覆盖 KV cache 管理与驱逐、视觉 token 压缩、低秩分解、稀疏注意力、上下文扩展、训练内存压缩与分布式通信压缩等多条路线。它们的共同目标是降低推理/训练的内存、带宽与算力，但收益高度依赖硬件、workload 形态与评估口径——跨硬件实测与结构化诊断基准正在成为该方向的方法论自觉。

针对这一问题，本文聚焦：Gated DeltaNet 循环状态矩阵压缩：跨层跨请求共享 value 基 + 生成期自适应低秩残差（每次写至多引入一个新方向），Spectral 谱截断/Plane 单平面旋转约简。论文摘要要点如下：

> Gated DeltaNet maintains a recurrent state matrix for every active request. With the model weights fixed, we calibrate a value basis shared across layers and requests and pair it with a low-rank residual that adapts during generation. Each write introduces at ……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 共享 value 基：跨层跨请求校准，摊销存储成本
2. 低秩自适应残差：生成期每次写至多引入一个新方向，控制秩增长
3. Spectral（谱截断）/Plane（单平面旋转）两种残差约简方式
4. INT8 打包系数（含基与 scale）+ CUDA Graph replay 保持解码吞吐

## 4. 实验设计与结果 (Experiments & Results)

- batch 8：共享基省 11.4% 常驻循环存储（vs 完全自适应分解）；INT8 达 9.17× 压缩（vs 稠密 FP32 状态）
- 4K prompt 预算：Spectral/Plane RULER -0.09/-0.26 分、LongBench <0.11 分
- Qwen3.5-4B batch 1：Plane 7.21× 压缩，RULER -0.04、LongBench -0.12
- batch 64：INT8 Plane 9.49× 压缩，CUDA Graph replay 下近稠密解码吞吐
- 完全自适应控制在 RULER 略高、LongBench 相近——共享基的小代价

## 5. 局限性与未来展望 (Limitations & Future Work)

- 仅适用线性注意力/状态空间类模型（Gated DeltaNet），普通 Transformer 不适用
- 共享基使完全自适应控制在 RULER 略占优——共享有质量代价
- INT8 打包有损，更低精度未验证
- batch 小时共享基优势缩小（摊销效应弱）

## 6. 学术启发 (Takeaways for My Research)

1. 循环状态是 KV cache 之外的另一大推理存储瓶颈——线性注意力模型同样需压缩
2. 共享基+低秩残差分解是有效结构：基摊销、残差个性化
3. 每写至多一个新方向限制秩增长；batch 大时共享基优势更明显（11.4% @batch 8）
