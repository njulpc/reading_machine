# Time Tells Difference: Temporal Mahalanobis-Guided Token Pruning in Large Video-Language Models (TimeTD)

## 核心速览

- **研究主题**：视频大模型（Video-LLM）视觉 token 压缩的"时间新颖性"建模——静态显著性剪枝会保留"显著但时间冗余"的内容、丢弃真正携带时序变化的 token。
- **一句话总结**：TimeTD 用递归高斯潜变量模型维护历史 token 池，以有界 Hellinger/Bhattacharyya 分数做帧级预算分配（时间变化大的帧分更多 token）、以马氏距离做帧内选择（距历史分布最远的 token 最不可替代），在 25% token 预算下 LLaVA-OneVision 平均精度保留 101.0%（反超稠密基线）、LLaMA-Video 精度 −0.5% 而 TFLOPs 降 80.5%、每样本选择额外耗时仅 0.59 s。

## 研究背景与动机 (Background & Motivation)

Video-LLM 输入帧数多、视觉 token 长，推理成本高。已有图像中心剪枝（FastV、VisionZip、SparseVLM 等）与视频专用方法（帧采样、帧重要性估计、动态预算、token 合并）都未显式评估"一个 token 相对历史上下文是否提供新颖的时间信息"。长视频中信息最丰富的 token 往往不是局部最显著的，而是相对先前观测引入有意义变化、更新累计时间上下文的那些。均匀或静态显著性剪枝因此会系统性丢失运动模式、场景切换与事件推进的关键 token。

## 核心方法与创新点 (Methodology & Innovations)

1. **历史 token 池的高斯潜变量模型**：token z_{t,k} 视为以帧潜中心 θ_t 为均值、对角协方差 C_t 的高斯样本；θ_t 的后验 q(θ_t|Z_{≤t})=N(μ_t, Σ_t) 有递归更新（Σ_t⁻¹=Σ_{t-1}⁻¹+K C_t⁻¹）。边际化得 token 预测分布 q(s|Z_{<t})=N(μ_{t-1}, Σ_{t-1}+C_t)——预测似然高=被历史解释充分=新颖性低。
2. **帧级预算分配（Hellinger 引导）**：当前帧分布 P_t=N(z̄_t, C_t) 与历史预测 P_{<t}=N(μ_{t-1}, Σ_{t-1}+C_t) 的 Bhattacharyya 距离（含均值漂移项 + 散布差异项 (1/2)·log detΓ/√(det C_t det(Σ_{t-1}+C_t))，Γ=(2C_t+Σ_{t-1})/2）度量帧的时间新颖性，据此分配全局预算。
3. **帧内马氏距离选择**：token 分数 d_t(s)=(s−μ_{t-1})ᵀ Σ̃_{t-1}⁻¹(s−μ_{t-1})，保留 top-n_t（最不可预测者）；首帧无历史时用与平均池化原型的余弦相似度。
4. **VIB 解释**：把选择表述为时序序列上的变分信息瓶颈——固定预算下最大化保留原序列信息。
5. **工程选择**：无正则对角协方差（full 协方差每样本耗时 127.3 s vs 对角 0.59 s）、全历史更新、首帧显著性选择；免训练、即插即用进 LLaVA-OneVision/LLaVA-Video。

## 实验设计与结果 (Experiments & Results)

- **设置**：LLaVA-OneVision（6272 token）与 LLaVA-Video（10816 token）；LongVideoBench、Video-MME、NExT-QA、MVBench；基线 FastV/SparseVLM/VisionZip/PruneVid/DivPrune/FastVID/FLASHVID/AOT/EarlyTom/DyCoke。
- **关键数字**：
  - LLaVA-OneVision 25% 预算：平均 63.3 vs 基线 62.7（101.0% 保留），全面高于 FLASHVID 62.3（99.3%）与 EarlyTom 62.6（99.8%）；15% 预算平均 62.2（−0.5）。
  - LLaVA-Video 25% 预算：平均 65.8（−0.5）、TFLOPs 80.2→15.6（−80.5%）、KV cache 1.99→0.47 GB（−76.1%）、LLM 推理 0.584→0.151 s；选择本身仅 0.0036 s。
  - 消融（Video-MME 25% 预算）：马氏 58.4 vs L2 57.3 vs cosine 57.1 vs random 57.1；动态预算与新颖性缺一不可；保留 token 的下游重要性 0.051 vs 随机 0.003，注意力贡献重叠 0.48 vs 0.27。
  - 效率：对角协方差+全历史更新 0.59 s/样本；full 协方差 127.3 s、shrinkage 39.3 s、low-rank 2.11 s——精度差 <1.7 点换来 216× 加速。

## 局限性与未来展望 (Limitations & Future Work)

- 高斯对角协方差假设对多模态 token 分布是粗略近似；low-rank/shrinkage 近似的精度-效率权衡仍不划算。
- 递归历史更新是顺序的（帧 t 依赖 t−1 的后验），无法并行处理帧，视频很长时累计漂移未分析。
- 首帧用原型余弦是退化方案；问题条件（question conditioning）未纳入选择（对比 CDPruner 的 instruction 条件 DPP）。
- 仅测到 25%/15% 预算；与 KV 量化、稀疏注意力的组合未探索。

## 学术启发 (Takeaways for My Research)

1. **"相对历史的新颖性"是视频剪枝的正确目标函数**：马氏距离把"显著"升级为"不可预测"，与 VP-OBS 的重建几何互补——一个是预测视角、一个是补偿视角，可以叠加（先马氏预筛、再 QP 补偿）。
2. **递归充分统计量是常数内存的流式方案**：μ_t、Σ_t 的递归更新让历史摘要 O(D²) 常驻，适合流式视频与在线场景，也适合 KV cache 压缩中的"历史 token 池"建模。
3. **协方差建模的成本敏感度**：对角 vs full 差 216× 而精度差 <1.7 点，提示分布建模类方法应先做复杂度-精度扫描再定稿。
4. 复现门槛低：递归高斯+Bhattacharyya+马氏选择约百行 numpy，可在小视觉编码器输出上全流程验证。
