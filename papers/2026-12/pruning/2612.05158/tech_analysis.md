# Semantic Token Ordering for Faithful Video Diffusion Acceleration (SemCurve)

> arXiv: 2612.05158 ｜ v1: 2026-12-03 ｜ 主分类: cs.CV ｜ 证据边界: 基于摘要与 abs 页，未精读全文。

## 核心速览

- **研究主题**：视频扩散模型中"免训练稀疏注意力"的 token 组织方式——位置分块忽视内容、特征聚类又不贴合 GPU tile/paged kernel。
- **一句话总结**：SemCurve 把语义分组与执行解耦：沿 1D 语义曲线重排 post-RoPE 的 query/key（MST 遍历 + 簇内 seriation），使固定大小 block/page 在簇边界上保持连贯、无需修改 paged attention kernel；配合 key 方差校正与误差感知路由，在 HunyuanVideo/Wan2.2 720p 上比最强基线 PSNR 高 0.48–1.76 dB 且速度不降，HunyuanVideo 上 1.69× 加速达 36.90 dB。

## 研究背景与动机 (Background & Motivation)

视频 DiT 的全局注意力是延迟大头，稀疏化是必然方向。现有免训练稀疏注意力的 token 组织有两难：（1）按位置分块——实现友好但对齐视觉内容差；（2）按特征聚类——内容连贯但聚类形状与 GPU tile/分页 kernel 不匹配，且会把连贯区域切到不同块。作者观察到：问题不在"怎么分块"，而在"按什么顺序排 token"——如果相邻 token 在序列顺序上也相邻，固定大小 block 就天然内容连贯。

## 核心方法与创新点 (Methodology & Innovations)

1. **1D 语义曲线排序**：对 post-RoPE 的 query/key 沿语义曲线排序——最小生成树（MST）遍历保证全局连贯、簇内 seriation 保证局部顺序；排好序后直接用**未修改的 paged attention kernel**。
2. **分组与执行解耦**：语义分组只决定"顺序"，不改变块结构——这是与聚类方法的本质区别：块大小、分页、kernel 全部保持硬件原样。
3. **key 方差校正**：对被跳过 page 的补偿引入 key 方差校正项，改善跳过 page 的近似质量。
4. **误差感知路由**：把预算保留给那些"补偿效果差"的 page，误差大的区域多算。
5. **CFG 下的连贯路由**：classifier-free guidance 两 pass 共享 pass 平均的语义曲线，并联合两 pass 的 page 选择，避免单独丢 page 造成的误差放大。

## 实验设计与结果 (Experiments & Results)

- **设置**：720p HunyuanVideo 与 Wan2.2；指标为相对 dense video 的 PSNR 与加速比。
- **关键数字**：
  - 比最强基线（聚类类方法）PSNR 高 **0.48–1.76 dB**，速度持平或更快；
  - HunyuanVideo 上 **1.69× 加速** 对应 **36.90 dB** PSNR。

## 局限性与未来展望 (Limitations & Future Work)

- 语义曲线基于 MST/seriation 的离线（或 per-sample）计算，排序本身有开销；动态分辨率的扩展性未讨论。
- 只验证到 720p 两个模型；更长视频、更高分辨率的累计误差与 page 漂移问题未知。
- key 方差校正与误差路由的超参（预算比例、校正系数）敏感性未报告。

## 学术启发 (Takeaways for My Research)

1. **"排序代替聚类"**是稀疏注意力组织的一个优雅范式：把"选哪些 token"转化为"按什么顺序排 token"，硬件兼容性自动继承。LLM 侧的 RoPE-aware KV 排序（如把相关文档片段排到相邻位置）是可探索的对应物。
2. **误差感知路由 + 预算保留**的思路可直接用于 MoE 的 expert 丢弃与 KV cache 驱逐策略：补偿差的区域多留预算。
3. CFG 共享曲线联合选 page 的技巧，对在双 pass（带/不带条件）推理的模型有普适意义——避免两 pass 选择不一致造成的失真。
