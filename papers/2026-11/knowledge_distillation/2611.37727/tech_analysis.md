# Granite Docling V2：层剪枝、logit 蒸馏与紧凑文档结构生成

- **arXiv ID**：2611.37727
- **论文标题**：Granite Docling V2: Technical Report
- **领域分类**：knowledge_distillation（兼含层剪枝与动态视觉 token 路由）
- **v1 提交时间**：2026-11-27 16:44:26 UTC，即北京时间 2026-11-28 00:44:26
- **证据范围**：arXiv 摘要页与官方 HTML 技术报告
- **原文链接**：https://arxiv.org/abs/2611.37727

## 1. 核心速览

- **研究主题**：构建 0.54B 与 2.2B 紧凑文档视觉语言模型，将页面直接转换为保留结构、位置和阅读顺序的 DocLang。
- **一句话总结**：2B 版本通过“40 层剪到 24 层、FFN 加宽、top-k logit KL 蒸馏”降低顺序解码深度，配合紧凑 DocLang、MTP 投机解码和 500M 版本的密度路由，在文档结构解析质量与吞吐间取得强折中。

## 2. 研究背景与动机 (Background & Motivation)

文档解析不仅要求识别文字，还需恢复表格单元、公式、代码、列表、标题层级和阅读顺序。平面 OCR 文本会丢失这些结构，而通用 VLM 生成 HTML 等表示可能输出较长、效率不高。

典型文档转换 batch 较小，decoder 的串行层数对延迟尤其敏感；相比之下，适度加宽 FFN 更易利用 GPU 并行。论文因此不追求单纯减少参数，而是通过 **减层增宽 + 蒸馏恢复**降低每 token 解码时间，并以紧凑输出语言减少生成 token 数。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. **结构保持的 DocLang**：每个元素携带类型、页面位置和阅读顺序，坐标映射为单 token；表格等结构比 HTML 使用更少 token。同一表示贯穿标注、训练与评测，避免指标只看扁平文本。
2. **2B 模型的结构化深度压缩**：从 Granite 4.0 1B 的 **40 层** decoder 出发，以文档数据上层输入/输出 hidden states 的角距离衡量重要性，删除最不重要的 **16 层**，保留 **24 层**；为保持参数量，将每个 FFN 从 4096 加宽到 **8192**。
3. **top-k logit KL 蒸馏**：未剪枝 40 层模型作为教师，24 层模型为学生恢复质量。该设计直接针对小 batch 的顺序解码瓶颈，得到约 **1.3×/token** 的 decoder 加速。
4. **两种紧凑配置**：500M 版本实际为 **0.54B**，使用 12 层 SigLIP2-base/16、28 层 Granite 4.0 350M，通常每 tile 64 个视觉 token；2B 版本实际为 **2.2B**，使用 27 层 SigLIP2-so400m/16、24 层语言模型，每 tile 256 token。页面以 512×512 tiles 输入，通常最多 32 个，双页展开可到 54 个。
5. **密度路由器**：500M 模型只在稠密页面走 fine route，将视觉 token 从每 tile 64 提至 256，而不是所有页面都付 4× token 成本。
6. **四阶段训练与 RLVR**：依次进行 caption 视觉语言对齐、分辨率/上下文课程下的 page-to-DocLang 预训练、SFT 和可验证奖励 RL。RL 引入元素级 credit assignment、prefix-conditioned rollouts 与 validity gate。
7. **MTP 投机解码**：三个单 Transformer 层 MTP heads 每步起草三个 token，再由主模型一次前向验证；heads 在 SFT 中联训，RL 后保持不改。

## 4. 实验设计与结果 (Experiments & Results)

评测覆盖十个文档 benchmark、**20,502 页**，指标包含 page-content `1-NED`、TEDS、公式 `1-NED`、TORE F1。作者修订了 ground truth 与 scorer，因此论文明确禁止把这些数值与原榜单直接比较。

- 2B 模型 pooled score **95.8**，高于 dots.mocr 的 93.5 和 MinerU2.5-Pro 的 93.0，在十项中的七项最佳；500M 达 **94.0**，也高于上述系统和 Nemotron 3.5 Parse 的 91.6。
- 2B 在 RealDocBench、VAREX、ParseBench v2 分别为 **91.3 / 97.7 / 92.6**；layout TORE F1 为 **90.9**，500M 为 89.8，均高于 MinerU2.5-Pro 的 87.6。
- RL 相对 SFT 将 2B/500M pooled score 分别提高 **1.3 / 6.5** 点，不可解析页由 **94→14 / 184→46**。
- 单 H100、vLLM HTTP 服务、2,078 个 ParseBench 页面上，2B 峰值 **10.07 pages/s**，无 drafting 为 6.80，提升 **1.5×**；500M 为 **18.49 pages/s**，无 drafting 为 14.19，提升 **1.3×**。2B 首个 draft token 接受率约 80%；500M 平均每解码步产出 3.0 token。
- 并非所有元素领先：2B 的表格 TEDS 89.8 低于 Chandra OCR 2 的 92.1（在共同匹配表格上的另一比较为 90.8 对 92.8），公式 `1-NED` 94.6 低于 97.2。

## 5. 局限性与未来展望 (Limitations & Future Work)

- 作者列出的失败包括长推导公式、罕见符号、稠密小字、并排表格误合并、少见上下标、手写体和未扩展文字体系。
- 2B 版本“约同参数量”的减层增宽主要优化顺序延迟，不等于同倍率权重压缩；实际收益依赖 GPU 对宽 FFN 的并行效率。
- 修订后的标注不是公共 benchmark 官方 ground truth，且 Explorer 是动态榜单，结果不能与原论文数字混排。
- 高分辨率的最多 32/54 tiles 仍产生显著视觉输入成本；密度路由只在 500M 版本使用。
- 后续可联合学习层剪枝与宽度分配、将密度路由扩展到 2B、改进表格和公式的结构化 RL 奖励。

## 6. 学术启发 (Takeaways for My Research)

1. 压缩目标应与真实瓶颈一致：小 batch 自回归场景下，减层可能比减宽更有效，即使参数量几乎不变。
2. 输出表示本身也是压缩变量；单 token 坐标和紧凑结构标签可减少自回归步数。
3. 层剪枝后的 logit 蒸馏、动态 token 路由和 MTP 是正交手段，可组合但必须分别核算精度、参数、token 与服务吞吐。
4. 对结构化生成任务，应把 validity、元素级结构、阅读顺序纳入评价，不能只测文本编辑距离。
