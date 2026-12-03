# SparseGUI: Accelerating Long-Horizon GUI Agents with Learned Sparse Attention

## 核心速览

- **研究主题**：长程 GUI agent 的稀疏注意力加速——agent 常需引用多步之前的截图视觉证据，保留全量历史代价高、截断/降采样又丢证据。
- **一句话总结**：SparseGUI 训练轻量 indexer 从冻结 agent 的稠密注意力分布蒸馏（KL，教师分布限在 eligible 位置即排除常驻 token 后归一化），推理时对每个解码 query 与层独立选择 top-2048 上下文 token（attention sink+近期窗口常驻），完整 KV 历史保留可被后续 query 再检索；自建 264 动作长程视觉依赖基准上 strict accuracy 48.9%（匹配全历史稠密，短历史仅 9.8%），EvoCUA-8B 五次 100 步回放整体模型时间加速 1.28×、160–196k 上下文每步 1.48×、解码 1.84×，配合 KV offload 峰值显存 24.3 GiB（稠密基线 46.6 GiB 且跑不完）。

## 研究背景与动机 (Background & Motivation)

GUI agent 每步输入当前截图+历史截图+文本指令/推理/动作记录，后期决策可能依赖很多步前的视觉细节（如七步前图表里的"66%"，当时不需要就没写进文本历史）。分析 2000 个全历史评测步发现：视觉 token 占全部输入 token 的 95.2%，其中 91.8% 来自历史截图——历史保真是刚需但成本巨大。两难：保留全历史注意力成本高；截断或降采样历史则丢失视觉信息。需要既保全分辨率全历史、又降低注意力成本的方案。

## 核心方法与创新点 (Methodology & Innovations)

1. **冻结骨干 + 轻量 indexer**：indexer 学习近似冻结 agent 的稠密注意力分布；每层每解码 token 计算因果注意力（跨 query 头平均）作教师，学生为 indexer 分数的 softmax，KL 散度优化；indexer keys 缓存复用。
2. **Resident-aware 训练**：常驻 token（attention sink + 近期窗口）始终保留、不参与动态选择预算竞争，因此把教师分布限制在 eligible 位置 D_t=P_t∖R_t 上重新归一化——防止监督目标被常驻位置稀释，让学习集中到动态可选上下文。
3. **全历史稀疏解码**：每 query×层独立取 top-B=2048 eligible 位置（式(4)）；未选中 token 留在完整 KV 历史中，后续 query 仍可检索（关键设计：错误可恢复）。选择频率消融显示每 K=2 token 重选一次最佳。
4. **KV offload**：未选中 KV 卸载到主机内存，峰值显存 24.3 GiB vs 稠密 46.6 GiB。
5. **基准构建**：长程视觉依赖基准（264 个动作），严格评分要求每条记忆需求全部通过；100 样本分层人工审计全部有效；证据掩码验证确实依赖远处视觉事实。

## 实验设计与结果 (Experiments & Results)

- **精度**：长程基准 strict accuracy 48.9% = 全历史稠密，短历史 9.8%；一般评测集 step accuracy 与稠密相当；OSWorld-Verified 平均任务分相当（在线评测沿用 EvoCUA 协议）。
- **效率**（EvoCUA-8B，五次 100 步回放）：整体模型时间 1.28×；160–196k token 上下文每步 1.48×；解码 1.84×；KV offload 下 100 步峰值 24.3 GiB，稠密基线 46.6 GiB 且中途 OOM。
- **选择行为**：indexer 选中的区域与 Oracle 注意力高度吻合；文本与视觉模态的选择行为有差异；排除常驻 token 监督是长上下文下内容 token 排序质量的关键（7.3 消融）。
- **消融**：预算 B=2048 是甜点（更小省不了多少时间）；K>2 的再选间隔掉精度且引入生成失败；常驻 token 可及性是基线 StreamingLLM/Quest 失败的根因之一。

## 局限性与未来展望 (Limitations & Future Work)

- 1.28× 整体加速中等（小上下文段加速不明显，收益随上下文变长才兑现）；indexer 选择本身有成本（已缓存 key 复用缓解）。
- indexer 从单个冻结 agent 蒸馏，换骨干/换任务需重新训练；跨 agent 泛化未验证。
- 只读选择不改变 token 表示——对需要融合历史细节的任务上限受限于注意力读取质量；与 token 合并/摘要的级联未探索。
- OSWorld 在线评测证据有限（OSWorld-V2），端到端任务成功率的统计功效受 rollout 数限制。

## 学术启发 (Takeaways for My Research)

1. **"可恢复稀疏"范式**：未选中 token 留 KV、后续 query 可再检索，把硬剪枝变成软索引——这与 VP-OBS 的"删除+补偿"、TimeTD 的"不可预测即保留"互补，提示稀疏注意力不一定丢弃信息，可以只是延迟读取。
2. **教师分布限定在竞争集上归一化**：resident-aware KL 的技巧（把"不参加竞争的 token"从 softmax 分母剔除）对所有"部分位置强制保留"的稀疏/压缩训练都适用。
3. **选择频率是精度-速度的新旋钮**：K=2 最佳、K>2 掉精度且有生成失败——动态选择的刷新率应作为超参报告。
4. 复现：indexer 蒸馏 + top-k 稀疏注意力可用小 VLM 在合成长上下文任务上复现核心 claim。
