# Not Every Token Deserves Softmax (Ark: Attention Routing Kernels)

## 核心速览
- **研究主题**：注意力内存的自适应压缩架构——每个 token 在每一层、每个 KV group 上由学习路由器选择"进 KV cache（softmax 核）"还是"折叠进固定大小循环状态（线性核）"。
- **一句话总结**：Ark 用逐 token 路由把一部分 token 的过去折入固定大小 recurrent state、其余留在 KV cache，400M–2B 规模下与 Transformer 及 GLA/GDN 混合架构精度相当，而显存约为 Transformer 的 1/10、比混合架构少 25–53%，64K 上下文解码比 GLA 混合快 1.8×、比 FlashAttention-4 快 3.8×。

## 研究背景与动机 (Background & Motivation)
- 自回归 LM 读取历史的方式由相似性核决定：softmax 注意力缓存每个 token（内存随长度线性增长）；线性注意力/SSM 把历史折入固定大小 recurrent state（内存恒定但无法精确召回任一 token）。
- 混合架构（Kimi Delta、Bamba 等）把两种核按层固定搭配，但粒度粗：每个注意力层仍缓存全部 token，内存依然随序列增长。
- 关键证据（Bick et al.）：检索虽依赖精确注意力，但只经过少数几个头、且在这些头里只召回少数 token——为"逐 token 自适应分配内存"提供动机。

## 核心方法与创新点 (Methodology & Innovations)
1. **逐 token 路由**：对每层 ℓ、每个 KV group g 单独参数化路由器 r̃_{ℓg}(x)=σ(W_R^{(ℓ,g)}x)，以阈值 τ 二值化：>τ 进 KV cache（指数核），≤τ 折入 recurrent state（线性核）；每个 query 同时读两种记忆。
2. **双目标路由器损失**：L_router = λ_approx·L_approx + λ_budget·L_budget；L_approx 用每序列均匀采样的 query 子集 Q 对全部因果 key 计算 KL（避免 O(T²)）；L_budget 以自适应 λ_budget（批均值压缩不足则增大、足够则减小）逼序列级压缩率 c*_lin。
3. **代价结构**：chunkwise 线性 pass 跑全部 T 个 token，指数注意力只跑保留的 T_k 个 key——两种核的成本落在不同 token 集合上。
4. **Ark mixer**：σ 路由 + LoRA 分支 + RMSNorm 的混合单元（Figure 4）。
5. 端到端训练路由器，推理时携带"固定大小 recurrent state + 保留 KV cache"。

## 实验设计与结果 (Experiments & Results)
- **规模**：400M–2B 参数，与 Transformer 及 GLA/GDN 混合架构对比。
- **精度**：语言建模与召回任务上具备竞争力；在同等内存下优于免训练 KV eviction 基线；单个采样 query 训练的路由器优于内容无关分配（后者即使多给至 4.6× KV 内存召回仍更差）。
- **内存/速度**：内存约为 Transformer 的 1/10，比 GLA/GDN 混合少 25–53%；64K 上下文 2B 模型解码 1.8× 于 GLA 混合、3.8× 于 FlashAttention-4。
- **机制分析**：常识任务仅靠 recurrent state 即可完成，但检索依赖 KV cache 中的少数条目——只把答案 token 移到 recurrent state 会使 400M 模型平均召回精度下降约 6 倍。

## 局限性与未来展望 (Limitations & Future Work)
- 需从头训练路由器，无法作为即插即用压缩套在现成模型上。
- 阈值 τ 与目标压缩率 c*_lin 为超参，不同任务的帕累托前沿需各自扫描。
- 预训练规模只到 2B，更大规模下路由策略是否涌现新形态未验证。

## 学术启发 (Takeaways for My Research)
1. **"哪些 token 值得精确召回"是可学习的路由问题**，这一抽象比"逐层选核"细一个数量级；对 Qwen3-0.6B 做 KV 压缩时，可训练类似路由器替代手工 eviction 规则。
2. 自适应 λ_budget 的增广拉格朗日式调度是控制压缩率目标的干净实现，比事后截断优雅，可直接复用。
3. "答案 token 放 recurrent state → 召回降 6 倍"的干预实验是理解混合记忆机制的范例，提示压缩策略应区分"检索型"与"归纳型" token。
