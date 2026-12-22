# Quantize Dynamics, Not States: Tangent-Preserving Quantization for Video Diffusion Transformers

- **arXiv ID**: 2612.32942
- **提交日期**: 2026-12-20（v1，abs 页 Submission history，2026-12-20 14:43）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-23
- **分析级别**: 精读（quantization）
- **证据边界**: 本分析基于 arXiv 摘要与 abs 页信息撰写，未逐句核对全文；所引数字均来自摘要。

## 核心速览

- **研究主题**: 视频扩散 Transformer 的 PTQ 新目标：保"相邻帧去噪响应差"（离散时间切线）而非逐状态保真，治闪烁与运动漂移。
- **一句话总结**: 作者指出现有视频扩散 Transformer PTQ 多为状态中心（state-centric）：校准低比特模型去匹配全精度权重、激活或采样状态的去噪输出，但状态保真不保证动态保真——点状小误差可跨帧波动，破坏去噪响应的演化，造成闪烁、运动漂移与场景不一致；根因是采样更新会把逐帧响应差传播进后续 latent 动力学；提出 TangentQuant 两阶段框架：切线格点构建（Tangent Lattice Construction，用状态+切线联合目标校准缩放，让运动敏感变化在舍入前可表示）与去噪引导投影（Denosing-Guided Projection，固定格点做 AdaRound 式权重舍入 + 全 DiT 输出重建）；Open-Sora 1.0/2.0 上一致改善生成质量、时间一致性与 FP16 保真度，W4A4 下 Open-Sora 1.0 相对最强基线 FVD-to-FP16 降 6.6%、VBench Overall Consistency 提升 15.5%。

## 研究背景与动机 (Background & Motivation)

- 视频扩散模型逐帧去噪，输出质量强依赖相邻帧之间响应演化的一致性（动态保真）。
- 现有 PTQ 目标都是状态中心：匹配权重/激活/某一采样状态的去噪输出——小点状误差在单帧上无害，跨帧累积却破坏响应演化。
- 该失配是结构性的：采样更新把逐帧响应差传播进后续 latent 动力学。
- 后果具体可见：闪烁（flicker）、运动漂移（motion drift）、场景不一致。

## 核心方法与创新点 (Methodology & Innovations)

1. **"量化动态，而非仅量化状态"原则**：把离散时间切线定义为相邻帧全模型去噪响应之差，将时间响应保持提升为核心校准目标。
2. **切线格点构建（Tangent Lattice Construction）**：用状态+切线联合目标校准量化缩放，使运动敏感的变化模式在舍入前即可被格点表示。
3. **去噪引导投影（Denoising-Guided Projection）**：固定格点后施加 AdaRound 式权重舍入，目标函数是全 DiT 输出重建（而非单层/单块局部重建）。
4. **两阶段解耦**：先解决"格点能否表示切线变化"，再解决"权重如何舍入以重建全模型输出"，分工清晰。

## 实验设计与结果 (Experiments & Results)

- 模型与数据：Open-Sora 1.0 与 2.0 视频扩散 Transformer。
- W4A4 Open-Sora 1.0：相对最强基线 FVD-to-FP16 降低 6.6%，VBench Overall Consistency 提升 15.5%。
- 定性结论：保持 FP16 级运动自然度，同时保有低比特效率；生成质量、时间一致性、FP16 保真度三个维度一致改善。
- 核心主张：时间响应保持是超越孤立状态重建的关键目标。

## 局限性与未来展望 (Limitations & Future Work)

- 切线目标依赖相邻帧对的校准样本构造，帧采样策略与运动内容覆盖度可能影响估计。
- 全 DiT 输出重建的校准成本高于单层方案，摘要未量化校准时间。
- 只在 Open-Sora 两版上验证；对更大规模视频 DiT（如 Wan2.1、CogVideoX）与图像扩散的迁移性未知。
- 未来方向：切线目标与 KV/激活量化的结合、自适应切线权重、向实时视频生成系统的部署优化。

## 学术启发 (Takeaways for My Research)

1. **"保动态而非保状态"**是可迁移的方法论思想：凡输出是演化过程（视频、音频、时间序列）的量化问题，都应把"差分保真"纳入目标。
2. 联合目标（状态+切线）的校准实现简单——在我们自己的 PTQ 管线中可加一项相邻帧/相邻步输出差的 MSE，成本低。
3. 对扩散模型部署有实际意义：W4A4 就能保住时间一致性，意味着视频扩散模型量化部署的可用位宽被拉低。
4. 证据边界：基于摘要；切线的精确定义、联合目标的权重与校准集规模以全文为准。
