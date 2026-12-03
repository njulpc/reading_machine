# QUOTE: 查询锚定非平衡最优传输的高效视频时序定位

- **arXiv ID**: 2612.02686
- **标题**: QUOTE: Query-Anchored Unbalanced Optimal Transport for Efficient Video Temporal Grounding
- **v1 提交日期**: 2026-12-01（cs.CV）
- **机构**: State University of New York at Albany（纽约州立大学奥尔巴尼分校）
- **代码**: 文中未给出公开代码链接

---

## 1. 核心速览

**研究主题**：视频时序定位（temporal grounding）中固定视觉 token 预算下的压缩——保查询相关证据与帧覆盖。

**一句话总结**：QUOTE 是一个**无参数**的查询锚定非平衡最优传输压缩器：每段 clip 至少分配一个输出 token 保时间覆盖，用查询相似度初始化锚点与源质量先验、clip 特征精炼锚点，再用 KL-非平衡传输把源 token 聚合为加权重心（匹配差的 token 少传质量）；在 QVHighlights 上把 128 帧压到 576 token（保留率 3.13%）比同预算 ToMe 高 **3.93** R1-avg 点、比未压缩 16 帧基线高 **15.05** 点且只用 1/4 视觉 token。

---

## 2. 研究背景与动机 (Background & Motivation)

密集帧采样提升时序覆盖，但 Video-LLM 视觉 token 开销剧增：LLaVA-NeXT-Video 每帧 144 个视觉 token，32 帧就是 4,608 个 token（还不含文本提示）。固定预算下加密采样与长视频处理不可兼得；直接减帧又损失时序粒度、漏掉短暂但关键的查询证据。

现有 token 削减两策各有死穴：
1. **query-free 聚合**（ToMe 式按视觉相似度合并）：紧凑预算下会稀释查询相关证据——视觉不显眼区域或短暂事件首当其冲（图 1a）；
2. **query-guided 选择**（GroundVTS 式全局 top-K）：被弃 token 的信息直接丢失；且相关性分数低估时，**某些帧可能一个 token 都留不下**，时间覆盖破功（图 1b）。

需要一种"查询引导的聚合"：既优先保留查询相关证据，又保证每个 clip 都有输出代表。

---

## 3. 核心方法与创新点 (Methodology & Innovations)

1. **分 clip 保底覆盖**：视频切成短 clip，每个 clip 至少 1 个输出 token（$\sum_k M_k = K$，预算 K 在 clip 间分配）——杜绝"整帧留白"。
2. **查询引导初始化**（§3.2）：以 query 均值嵌入 $\mathbf q$ 对每个 clip 内 token 打分，Top-M 作初始锚点；同时用查询相似度设定每个源 token 的**传输质量先验**——相关性高的 token 自带更大质量。
3. **支撑精炼**（§3.3，support refinement）：锚点用 clip 内全部特征做 H 步精炼，纳入初始未选 token 的内容信息，避免锚点只代表初始高相关子集。
4. **KL-非平衡传输合并**（§3.4）：用 KL-unbalanced 传输计划连接全部源 token 与精炼锚点，**放松源/目标边际约束**——与锚点匹配差的源 token 传输质量少于其先验（减少污染）；压缩 token 为传输加权的源特征重心。
5. **免参数集成**（§3.5）：插在 multimodal projector 与 LLM 之间，随标准 projector + LoRA 微调一起训练，**不引入任何可训练参数**；复杂度分析见 §3.6。

---

## 4. 实验设计与结果 (Experiments & Results)

**设置**：Charades-STA、QVHighlights、ActivityNet Captions 三基准，主用 LLaVA-NeXT-Video；Charades-STA 上另测 LLaVA-OneVision 与 Qwen2.5-VL。对比 ToMe 等压缩基线与未压缩基线。

**主要结果**：
- **QVHighlights**：128 帧 → **576 token（保留率 3.13%）**，比同预算 ToMe **+3.93** test R1-avg；比未压缩 16 帧基线 **+15.05** 点，视觉 token 只用其 **1/4**；
- **Charades-STA（LLaVA-NeXT-Video）**：32 帧 → **288 token**，TTFT **1.35×** 加速，峰值显存 **−11%**；
- 三个基准、三个 backbone 上一致优于 ToMe（同紧预算）；
- **消融**（4.4）：查询条件化、边际放松、支撑精炼三者互补；源质量适应行为在放松边际下得到刻画（匹配差的 token 传输质量被自适应削减）；
- **效率**（4.5）：压缩本身几乎无开销（无参数、每 clip 内小矩阵传输）。

---

## 5. 局限性与未来展望 (Limitations & Future Work)

1. 每 clip 至少 1 token 的保底分配在长视频 clip 数多于预算 K 时会失效（需要两级分配策略）；
2. 查询依赖意味着压缩结果不可跨 query 复用——同一段视频不同 query 需重新压缩（query-agnostic 预压缩的正交取舍）；
3. 在 Qwen2.5-VL 等新架构上只验证了 Charades-STA，跨架构稳健性证据有限；
4. 传输计划用 Sinkhorn 式迭代，H 步精炼与 clip 长度的权衡未充分讨论。

展望：非平衡传输的质量自适应机制可平移到 KV 压缩与 Agent 记忆写入；"每区域保底 + 质量自适应"的分配框架可推广到任意预算约束的聚合问题。

---

## 6. 学术启发 (Takeaways for My Research)

1. **"保底覆盖 + 查询引导 + 质量自适应"三位一体**是紧预算压缩的通用配方：先保证没有区域被饿死，再让相关性分配质量，最后用非平衡传输让不匹配者自动少贡献。
2. **KL-非平衡传输放松边际**比硬约束聚合更懂"拒绝"：匹配差的 token 少传质量，这比强行归一化更抗噪声——值得引入 token 合并/池化设计。
3. **免参数压缩 + 随微调共训**的工程路径极轻：压缩器不进参数账本、不进优化器，落地成本接近零，做压缩工具时优先考虑这种集成方式。
4. 用"比未压缩低采样基线少 4 倍 token 还高出 15 点"的对比叙事，同时论证了压缩对覆盖与成本的双重价值，值得借鉴。
