# YOYO: Training-Free Revisable Visual Token Compression for Video LLMs

- **arXiv ID**: 2612.10203
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.CV（视频 VLM token 压缩 / 免训练）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 免训练、可修订（revisable）的视频视觉 token 压缩：先粗后细，缓存辅助的追补计算（catch-up）允许在低预算下先压缩、必要时再修订。
- **一句话总结**: YOYO 在四基准上于匹配 FLOPs 下超越强免训练基线（LLaVA-OneVision 与 Qwen2.5-VL 双双在每个评测预算取得最高平均精度）：LLaVA-OneVision 上 5% 视觉 token 预填充预算（含追补）保持 97.5% 无损精度；LongVideoBench 上仅用 9.4% 预填充 FLOPs 超过未压缩模型，首 token 时间加速 2.33×。

## 研究背景与动机 (Background & Motivation)

- Video LLM 通过采样有限帧处理长视频；预填充所有视觉 token 的成本随序列长度平方增长，64 帧在 LLaVA-Video 中已达约 10,800 视觉 token。
- 现有方法：进入 LLM 前用视觉显著性/时空冗余减 token；LLM 内用问题感知注意力剪 token；混合法两段结合。
- 免训练方法已能以小部分 token 保多数精度，但固定预算下的错误不可逆——YOYO 引入"可修订"机制。

## 核心方法与创新点 (Methodology & Innovations)

1. **可修订压缩**: 压缩决策可分阶段修订，而非一次定死。
2. **缓存辅助追补（3.4）**: 追补计算计入 FLOPs 账本，保证对比公平——5% 预算含追补。
3. **免训练**: 不更新权重，即插即用于 LLaVA-OneVision 与 Qwen2.5-VL。
4. **匹配 FLOPs 对比协议**: 与现有免训练基线在等 FLOPs 下比较，5% 预算处优势最大（图 1c）。

## 实验设计与结果 (Experiments & Results)

- **核心数字 1**: LLaVA-OneVision 上 5% 视觉 token 预填充 FLOPs（含追补）保持 97.5% 无损平均精度。
- **核心数字 2**: LongVideoBench 上 9.4% FLOPs 超未压缩模型，首 token 时间 2.33× 加速。
- **泛化**: 四基准全预算点最高平均精度（Qwen2.5-VL）；与常规压缩法对比见图 1。

## 局限性与未来展望 (Limitations & Future Work)

- 追补机制的缓存开销与"含追补预算"的口径需在更长视频上检验。
- 超未压缩模型的结果（LongVideoBench）提示压缩可能起正则作用，机制未深挖。
- 限于两个骨干与四基准，向音频-视频多模态扩展未验证。

## 学术启发 (Takeaways for My Research)

1. **"可修订压缩"是免训练方法的关键升级**: 先粗后细+追补让低预算决策风险可控，把"预算-精度"权衡从静态变为动态——对 KV cache 压缩同样有启发（先激进稀疏、再按需回补）。
2. **FLOPs 账本必须含追补**: 许多"高效"方法漏算追补/后处理开销，YOYO 的口径更诚实。
3. 97.5%@5% 预算显示视频 token 冗余度极高，且"压缩超无损"现象值得作为研究课题。
