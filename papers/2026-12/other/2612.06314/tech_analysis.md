# ScaleTok: How Should Latent Token Budgets Scale for Diffusion Transformers?

## 核心速览
- **研究主题**：扩散 Transformer（DiT）输入的 latent token 预算随图像面积该如何增长——固定、开方还是线性？
- **一句话总结**：ScaleTok 用连续视觉 tokenizer（CAPE 位置嵌入 + 学习 latent token 集）解耦 latent 序列长度与 patch 网格，在 ImageNet-1K 四几何上联合训练比较三种分配规则，发现**开方分配**在 512×512 时以一半视觉 token 逼近线性分配的重构保真度，DiT-XL 每步去噪 FLOPs 估计降低 53% 且生成 gFID 相当（1.73）。

## 研究背景与动机 (Background & Motivation)
- 原生多分辨率/多宽高比训练是生成模型的重要方向，但标准 patch tokenizer 的视觉 token 数随图像面积线性增长，DiT 自注意力成本随 token 数**二次**增长——视觉 token 预算直接决定下游训练与推理成本。
- 可变长 tokenizer（ViTok、ChannelTok、BudgetPix 等）允许中间预算，但"预算该随面积多快增长"缺乏受控比较：固定预算（类隐式神经场）与线性预算（类网格 tokenizer）是两个极端。
- 附带问题：多出来的文本位置（padded text positions）在视觉预算受限时是否起 register token 的作用？

## 核心方法与创新点 (Methodology & Innovations)
1. **连续 tokenizer**：一组学习 latent token 通过注意力读取 2D patch 网格，形成紧凑 1D 表示 Z∈R^{K×d_z}；生成器把每个 token 投影到宽度 D，每块成本 O(KD²+K²D)。
2. **CAPE 位置嵌入**：Continuous Aspect-Aware Positional Embeddings 先把共享坐标网格裁剪到目标宽高比再插值，使单一 tokenizer 可跨几何工作。
3. **三种分配规则**：K_ρ = max(K_base, round(K_base·ρ(a)))，ρ_fixed=1（分辨率无关，类隐式场）、ρ_sqrt=√a（开方）、ρ_linear=a（线性）；每个配置一个 tokenizer、跨四几何联合训练。
4. **容量-预算解耦实验**：固定类名与视觉预算，改变 padded 文本位置数量（128→256），区分 tokenizer 内可用容量与传给生成器的视觉预算。
5. 在四种 ImageNet-1K 几何上训练 ViT-B/16 主干配置，比较重建 FID 与生成 FID 及估计的 DiT-XL 每步 FLOPs。

## 实验设计与结果 (Experiments & Results)
- **核心结果**：512×512 下开方分配以一半视觉 token 达到接近线性的重构保真度，gFID 相当（1.73 vs 线性），每步去噪 FLOPs 降 53%；256×512 与 512×512 的对比图显示细节（鸟头 5×、狐猴尾 4× 裁剪）在开方下与线性相当。
- **文本位置的作用**：较大图像尺寸下，增加文本位置（128→256）在固定与开方分配下**降低**重建 FID，但在线性分配下**升高**——与 register token 在视觉容量受限时的作用一致。
- 结论：视觉 token 预算可随面积**亚线性**增长，开方是 fidelity-cost 的甜点。

## 局限性与未来展望 (Limitations & Future Work)
- 只在 ImageNet-1K 类条件生成上验证，文本到图像/视频与更高分辨率下的开方律是否保持未知。
- 生成评估受限于 DiT-XL 成本估计与 gFID，未做大规模人类评测。
- 与按内容复杂度分配（BudgetPix、ARTA 类）结合的空间未探索。

## 学术启发 (Takeaways for My Research)
1. **"预算-面积标度律"是压缩的新问题维度**：不仅"压多少"，还有"预算如何随输入规模分配"；开方律提示序列长度压缩可以跟随面积亚线性扩展，这对长上下文 KV 预算分配（随上下文长度如何设预算）是直接类比。
2. CAPE 的"裁剪共享坐标网格再插值"是实现跨几何单一 tokenizer 的简洁方案，工程上易于复现。
3. 文本位置在受限预算下呈现 register 式作用的发现，说明多模态模型中"给生成器多余容量"有时是有益的——压缩视觉端时不必同时压缩全部模态。
