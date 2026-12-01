# Generative Ising Models on a Quantum Annealer：固定耦合生成能量的蒸馏

- **arXiv ID**：2611.37899
- **论文标题**：Generative Ising Models on a Quantum Annealer
- **领域分类**：knowledge_distillation（能量模型 / 硬件约束蒸馏）
- **v1 提交时间**：2026-11-27 18:44:42 UTC，即北京时间 2026-11-28 02:44:42
- **证据范围**：arXiv 摘要页与官方 HTML 全文（含 QPU/SQA 交叉评估附录）
- **原文链接**：https://arxiv.org/abs/2611.37899

## 1. 核心速览

- **研究主题**：把配置相关的 HyperIsing 生成能量蒸馏为可编程量子退火机上的固定二次 Ising Hamiltonian。
- **一句话总结**：作者用可解析边缘化辅助自旋的二次学生逼近 323 万参数教师，仅有 6,362 个可训练系数，并显示 QPU 负样本微调能显著提升同分布硬件采样质量，但收益具有明显采样器依赖性。

## 2. 研究背景与动机 (Background & Motivation)

HyperIsing 教师针对每个输入配置动态生成局部场和耦合，可隐含高阶相互作用；量子退火硬件一次退火却只能执行固定二次耦合。直接把动态高阶能量写入硬件通常不可行。

论文将“模型压缩”理解为从灵活神经能量函数到固定图、固定二次系数的硬件可执行表示，同时引入辅助自旋增强学生表达能力。关键问题是：小模型能否保留分类与条件生成能力，以及硬件样本微调是否真正跨采样器泛化。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. **二值潜码与 HyperIsing 教师**：冻结的二值 autoencoder 将图像映射为 `d=32` 个 latent spins，拼接十位类别编码。残差 MLP hypernetwork 针对配置生成 `h_i(s,c)` 与 `J_ij(s,c)`；教师通过排序、类别交叉熵与能量幅度正则训练，蒸馏时冻结。
2. **带辅助自旋的二次学生**：学生含 32 个 visible spins 与 **128 个 auxiliary spins**，辅助单元彼此无耦合。其可见自由能可解析求和：`F=U-sum_j log[2 cosh(u_j)]`，从而以二次物理结构表示更高阶 visible interactions。
3. **多目标能量蒸馏**：损失为 `L_KD = L_delta + 0.25 L_shape + L_class`，分别匹配同类代码对能量差、全局居中能量形状和教师软类别分布。训练代码来自真实数据、腐蚀/均匀代码及教师采样轨迹。
4. **硬件嵌入与采样**：类别通过固定系数 clamp，不作为额外测量变量；固定 minor embedding 将 **160 个逻辑自旋嵌入 1,071 个物理量子位**。采用 500 μs 线性 forward schedule、每次请求 100 reads、gauge 变换和多数投票修复链。
5. **采样器内微调**：以真实代码正 batch 和当前学生采样的负 batch 最小化自由能均值差。每次更新使用 **400 个真实 codes 与 100 个采样 codes**，共 **100 次 Adam 更新**，十次打乱遍历十个类别。
6. **交叉评估设计**：分别用 QPU 与 logical-graph SQA 提供负样本，再在同一权重上交叉评估，直接检验“训练采样器与评估采样器一致”是否决定收益。

## 4. 实验设计与结果 (Experiments & Results)

- dense 学生仅 **6,362** 个可训练系数，教师为 **3,231,690** 个，约缩减到教师系数量的 1/508；二者均不包含共享 autoencoder 与评估 CNN。
- MNIST 10,000 张测试图分类：教师 **91.02%**，dense、Sparse 8/32、Sparse 8/16 学生分别为 **88.03% / 88.36% / 87.35%**。
- 三个学生的 QPU 评估中，硬件样本微调将条件准确率由 **64.39% 提至 85.08%**，CNN 特征空间 macro recall 由 **19.62% 提至 40.47%**。
- 同一硬件微调权重在 logical-graph SQA 评估下，准确率由冻结模型的 85.73% 降至 **78.28%**；SQA 微调并在 SQA 评估时 recall 达 **50.98%**。每个评估采样器的最高 recall 都来自匹配采样器微调。
- 半像素遮挡的 restoration 中，visible-space 采样获得 **98.0% CNN accuracy / 91.0% sampled-label accuracy**，joint annealing 为 93.3% / 62.3%；这说明边缘化辅助变量对有限采样预算很重要。

## 5. 局限性与未来展望 (Limitations & Future Work)

- 最大结论是**采样器依赖**：硬件微调提升并不必然迁移到另一种采样分布，不能把单一 QPU 评估当作普遍生成质量提升。
- 实验局限于 32 维 MNIST 二值潜码和固定 autoencoder；高维自然图像、更多类别和更复杂条件生成尚未验证。
- 参数量大幅缩减不代表物理资源同比缩减：160 逻辑自旋仍占用 1,071 物理量子位，minor embedding 与断链处理是实际瓶颈。
- 论文的交叉实验改变负样本来源，但没有逐一分离 annealing schedule、embedding、freeze-out 等因素；作者建议控制变量研究各环节。
- 后续可研究采样器鲁棒/分布鲁棒微调、跨 embedding 正则，以及 classification accuracy 与 coverage recall 的多目标优化。

## 6. 学术启发 (Takeaways for My Research)

1. 对硬件约束蒸馏，表达形式（固定二次 Hamiltonian）与参数量同等重要；辅助变量的解析边缘化是提高表达能力的有效工具。
2. 生成模型的训练采样器和评估采样器必须交叉报告，否则容易把适应采样偏差误认为普遍质量提升。
3. 条件准确率与覆盖召回可朝相反方向变化，压缩后的生成评估必须同时测保真和多样性。
