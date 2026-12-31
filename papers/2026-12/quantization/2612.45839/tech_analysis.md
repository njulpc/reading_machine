# TetraBack: Identifying and Correcting Optimization Bias in Microscaled 4-bit Training

- **arXiv ID**: 2612.45839
- **提交日期**: 2026-12-29（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-31
- **分析级别**: 深度精读（quantization）
- **证据边界**: 本分析基于 arXiv 官方 HTML 全文，数字引自正文与 Table 1–2、Fig. 1–8。

## 核心速览

- **研究主题**: MXFP4 W4A4 量化感知训练（QAT）中，激活量化对**训练动力学**的隐性伤害——传统 matrix-wise STE 反向近似丢失了经 group 共享 scale 传递的梯度路径，导致 Pre-FFN RMSNorm 权重与激活幅度持续异常增长（优化偏置），而非低比特表示本身的局限。
- **一句话总结**: 清华/DeepSeek 团队发现 W4A4 QAT 中激活幅度与 Pre-FFN Norm 权重持续漂移（W4A4 相对 W4A16 的训练损失差距从 warmup 末 0.10% 扩大到训练末 0.97%），归因于 STE 忽略 group absmax scale 的梯度贡献，提出仅在反向恢复该 scale 路径的 TetraBack 修正（前向不变、零推理开销），在 3B–94B MoE 上一致降低训练损失、最高恢复激活量化引入损失差距的 41%，MoE-94B 21 个基准平均 +0.69pp、SFT 后 IFEval/GSM8K/MATH-500 提升 2.40–3.14pp，并可推广到 NVFP4。

## 研究背景与动机

1. **W4A4 是 4-bit 推理加速的必要条件**: MXFP4/HiF4/NVFP4 硬件普及使权重 4-bit 成熟（如 gpt-oss 在 MoE 权重上用 MXFP4），但要吃到原生 4×4 矩阵乘加速必须同时量化激活（W4A4），而激活量化带来的精度损失即便用 QAT 仍显著。
2. **现有工作只改进前向表示**: outlier 补偿、旋转、选择性高精度计算等都没解释"为什么 W4A4 训练长期落后 W4A16"，且常增加推理开销。
3. **观察到的异常现象**: 对 routed-expert FFN 做 MXFP4 W4A4（反向用 BF16/MXFP8）训练时，MoE 输出幅度与 Pre-FFN RMSNorm 权重持续爬升，而无激活量化时不出现；限制 Norm 增长能改善 W4A4 训练却对无量化基线几乎无影响——说明漂移是有害的优化产物。

## 核心方法与创新点

1. **优化偏置的定位（归因）**: group-wise 微缩放量化中，每组 scale 由组内 absmax 元素决定；matrix-wise STE 把量化器 Jacobian 近似为单位阵，完全丢失"其他组元素经共享 scale 影响组内全部量化输出"的梯度路径。该缺失造成 Norm 梯度统计的小幅系统偏移与每步更新上明显的"Norm 增长"偏置（Fig. 6）。
2. **TetraBack 梯度修正**: 推导完整 group-wise 链式法则（附录 C），补回经 scale 的梯度项：对 group scale s = absmax(x)/Q_max，用**简单线性 surrogate ŝ(x)=x**（仅反向使用）使 scale 可微，组合输入梯度由对角项 + scale 项构成；前向 MXFP4 计算完全不变，推理零开销。
3. **仅激活侧修正的论证（附录 E）**: 权重侧 scale 是训练变量、其梯度由优化器直接处理，而激活侧 scale 是**输入的函数**，STE 的缺失在此处造成系统性偏置，因此修正集中作用于激活量化。
4. **消融**: 仅对角修正（忽略 scale 交叉项）会留下大量 Norm 漂移、效果次优（App. G.4 受控消融）；与 Hu et al. (2025) 的不完整 group-wise 链式法则对比并给出正确完整形式。
5. **规模验证**: DeepSeek-V4 适配的 MoE-3B（3B 激活）到 DeepSeek-V4.1-Flash 适配的 MoE-10B/21B/46B（文本）与 MoE-94B（多模态），覆盖 MXFP4 与 NVFP4。

## 实验设计与结果

- **训练设置**: 仅对 routed-expert FFN 的两个线性投影做 MXFP4 W4A4；W4A16 为权重侧参考，W4A8/W8A8 为更大模型基线；MoE-3B 反向 BF16，更大模型反向 MXFP8。
- **训练损失差距**: W4A4 vs W8A8 的相对损失差距在 10B–46B 文本模型与 94B 多模态模型上均被 TetraBack 一致收窄，最高恢复 41%（MoE-3B 上恢复至接近 W8A8 水平，Fig. 2）。
- **MoE-94B 基模型评估（Table 1）**: 13 文本 + 8 多模态共 21 基准，TetraBack 平均 +0.69pp（超过配对 bootstrap 标准误两倍以上），22 个 Pile 验证子集损失全部下降。
- **SFT 后评估（Table 2）**: UltraChat-200k 1 epoch + MetaMathQA 3 epoch，保留预训练精度设置，IFEval/GSM8K/MATH-500 零样本全部提升 2.40–3.14pp（三个 SFT seed）。
- **机制分析**: TetraBack 纠正 Norm 权重梯度径向分量统计与每步更新的增长偏置；激活幅度与 Norm 轨迹回归到无量化基线附近；漂移强度随量化误差增大而增强（G.1），跨架构与 SwiGLU clamping 设置持续存在（G.2）。

## 局限性与未来展望

1. 验证集中在 DeepSeek 系 MoE 架构（3B–94B）与 routed-expert FFN 投影；对 dense 模型与 attention 投影量化只做了"部分架构有效"的初步推广。
2. surrogate 选择（线性）虽简单，但对极端分布下的 scale 近似精度未系统理论刻画（附录 D 讨论了替代设计）。
3. 修正作用在训练期，要求从头 QAT 或继续训练，不适用于纯 PTQ 场景。
4. 0.69pp 的基模型平均增益在单基准上不一定显著，价值主要体现在长训练 horizon 的损失差距收窄与 SFT 后的稳定增益。
5. 未来方向: 与 outlier 补偿/旋转前向方法正交组合、推广到更多 QAT recipes、形式化分析 scale 路径缺失对收敛速率的影响。

## 学术启发

1. **"训练动力学诊断"是被低估的量化研究方向**: 前向误差之外，STE 等反向近似的系统性偏置会在长训练中以"Norm/激活漂移"形式累积放大——做低比特 QAT 时应把内部统计量（Norm 权重 RMS、激活幅度）纳入常规监控。
2. **零推理开销的反向修正范式**: 只改 autograd、不改前向，是与前向补偿类方法正交的新维度；对微缩放格式（E8M0 scale 依赖 absmax）这类"scale 由数据决定"的量化器尤其关键。
3. **group 共享参数会放大梯度近似误差**: 凡是"一个统计量决定整组映射"的量化（absmax、per-token scale）都应检查 STE 是否丢失组内交叉项——这条经验可直接迁移到 MXFP6/NVFP4 及 KV 量化训练中。
4. 大规模（94B MoE）+ 多阶段（基模型→SFT）的验证范式值得学习：基模型 benchmark 排序与损失排序可能不一致，SFT 后评估更能反映实际部署质量。
