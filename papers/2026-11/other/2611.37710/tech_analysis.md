# Learning Dual-Continuous-Time Schedules：扩散特征缓存的双连续时间调度

- **arXiv ID**：2611.37710
- **论文标题**：Learning Dual-Continuous-Time Schedules for Diffusion Caching
- **领域分类**：other
- **v1 提交时间**：2026-11-27 16:30:12 UTC，即北京时间 2026-11-28 00:30:12
- **证据范围**：arXiv 摘要页与官方 HTML 全文（方法、实验及结论）
- **原文链接**：https://arxiv.org/abs/2611.37710

## 1. 核心速览

- **研究主题**：在严格全网络计算预算下，联合学习扩散模型 full computation 与 cached computation 的时间位置和交叉顺序。
- **一句话总结**：该方法用两个正归一化 simplex 间隔向量表示双时间线，以最终图像反馈和 RLOO 学习连续调度，在 SD3 Medium/SD3.5 Large 的八种缓存设置中均改善 LPIPS 与 SSIM，并实现 1.33–2.62× 加速。

## 2. 研究背景与动机 (Background & Motivation)

扩散模型需要串行执行多次网络评估，特征缓存通过复用或外推历史特征减少 full-network evaluations。已有方法常在每个离散步决定“算还是缓存”，或者只调整 full computation 的时间而保持操作顺序固定。前者难以连续适配轨迹几何，后者无法利用 full/cached 操作交叉顺序对 cache history 的影响。

仅最小化每个缓存位置的局部预测误差也不充分：Euler 更新中，局部速度误差还要乘对应积分步长。一个误差略大的缓存预测若只作用于很短区间，可能比误差较小但跨越长区间的预测更好。因此，论文把刷新位置、缓存位置和相邻步长作为一个整体，从最终图像质量直接优化。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. **严格预算的双时间线**：设总更新数为 `N`，其中恰好 `K` 次为 full computation。full 时间点从 0 开始，以 `K` 个正间隔表示；`N-K` 个 cached 时间点以 `N-K+1` 个正间隔表示。两组累计和分别给出时间点，再按 progress 排序并合并。
2. **连续自由度与离散顺序统一**：两个 simplex 合计具有 `(K-1)+(N-K)=N-1` 个连续自由度，始终严格保持 `K` 次 full computation。正间隔保证同族内部顺序，异族时间点交叉则自然改变 full/cached 的操作顺序及缓存依赖，无需额外预算惩罚。
3. **围绕均匀调度的残差高斯策略**：对两个间隔向量做可逆 log-ratio 变换，在 `N-1` 维无约束坐标上建模高斯策略；均值是均匀参考调度的变换值加可学习残差，从而从合理初始化开始探索。
4. **最终图像反馈的 RLOO**：以 full 28-step 参考与候选生成图之间的 patchwise LPIPS 为保真成本，减去权重 `α=7` 的 HPSv2 偏好奖励。每个 prompt—noise 对采样 `S=6` 个候选，以其他候选成本均值作为 leave-one-out baseline，用 score-function 梯度只更新调度策略，生成器、缓存后端和评分器全部冻结。
5. **零在线调度开销**：推理时取策略均值的确定性解码，离线预计算并共享给同设置下所有 prompt 和 latent；运行时不做在线 probing，也不增加每步搜索开销。
6. **同时优化步长与缓存历史**：对一阶 forecasting，历史点间距、外推距离和合并后 Euler 步长会共同决定误差，因此双时间线比只学 binary mask 更完整。

## 4. 实验设计与结果 (Experiments & Results)

实验覆盖 SD3 Medium 与 SD3.5 Large，生成分辨率为 **512×512**，固定 **28** 次 Euler 更新，使用 200 个 DrawBench prompt、每 prompt 5 个 seed，共 **1,000** 张图。预算为 `K=7/14`，分别对应 25% 和 50% full computations；后端包括零阶 feature reuse 和一阶 forecasting。对比 Uniform、ReCache、SeaCache、DiCache。

- **八种设置的一致性**：在 2 个模型 × 2 个后端 × 2 个预算中，该方法均取得最低 LPIPS 和最高 SSIM；`K=7` 时六项保真/偏好指标全部优于对比方法。
- **紧预算代表性结果**：一阶缓存、`K=7` 时，SD3 Medium 的 LPIPS 从 ReCache 的 **0.3905 降至 0.2395**，相对降低 **38.7%**，SSIM 从 0.5093 提至 **0.7097**；SD3.5 Large 的 LPIPS 从 **0.3188 降至 0.2779**，降低 **12.8%**，SSIM 从 0.6474 提至 **0.6845**。
- **较宽预算的折中**：`K=14` 时 LPIPS 相对 ReCache 的下降只有 **0.2%–7.5%**，SSIM 仍全部改善，但部分 ImageReward、PickScore 或 HPSv2 指标存在小幅折中，不能概括为所有设置所有指标都胜出。
- **速度**：相对完整 28-step 推理达到 **1.33–2.62×** 加速，平均时延与 Uniform caching 的差异仅 **-0.25% 至 +0.86%**，说明主要收益来自调度位置，而不是额外运行开销。
- **消融**：在 SD3.5 Large 上，joint 方法相对 fixed-mask 控制在四个设置中均取得更低 LPIPS；但 zero-order `K=14` 时，只学 full timing 的 LPIPS 0.1172 优于 joint 的 0.1294，说明联合学习并非每个局部对照都最佳。
- **轨迹诊断**：32 prompt × 2 seed 的局部分析中，累计步长加权误差平均下降 **14.7%–79.4%**。`K=7` 时平均局部误差反而上升，但 cached integration span 明显缩短，验证了“误差大小 × 积分权重”共同决定最终偏差。

## 5. 局限性与未来展望 (Limitations & Future Work)

- 每个模型、缓存后端和预算 `K` 都要单独训练策略，迁移到新模型或新预算并非零成本；训练还需要 full-computation reference、LPIPS 和 HPSv2 评分。
- RLOO 每个训练样本要生成多张完整图像，虽然推理调度无额外开销，离线训练成本较高，论文主文未将其折算为统一训练时长。
- 目标包含 HPSv2，可能偏向该奖励模型的审美；`K=14` 的部分偏好折中说明单标量成本不能覆盖所有质量维度。
- 目前主要验证 28-step Euler、两种缓存后端和两类 SD3 模型；对其他求解器、视频扩散、LLM 特征/KV cache 的泛化需要重新验证。
- 局部累计误差只是诊断量而非全局误差上界。未来可联合学习缓存规则、采样器和高阶求解器，并研究一个策略跨预算条件化。

## 6. 学术启发 (Takeaways for My Research)

1. **预算约束应进入参数化**：用 simplex 天然保证恰好 K 次 full computation，比软惩罚更稳定，也便于公平比较不同调度。
2. **缓存决策和数值积分不能割裂**：局部预测最准不等于最终轨迹最好，步长与误差的相关结构是可独立优化的自由度。
3. **离线学习、在线常量调度是实用折中**：把昂贵搜索留在训练期，在部署时只读取静态表，可避免自适应 probing 的额外计算。
4. **压缩方法应做逐设置对照**：八种主设置一致改善很强，但消融仍存在单项反例；精读时不应把总体趋势写成无条件优胜。
