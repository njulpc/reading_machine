# OVGGT++: Stable KV-Cache Retention for Constant-Cost Streaming Visual Geometry

- **arXiv ID**: 2612.08657
- **提交日期**: 2026-12-05（v1，abs 页 Submission history）
- **主分类**: cs.CV（流式视觉几何 / KV cache 保留）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 免训练在线流式 3D 视觉几何框架 OVGGT++，通过自选择 token 缓存（SSTC）+ 帧相干保留机制（FCRA）在固定内存与算力下处理任意长视频。
- **一句话总结**: 纯 token 级淘汰的流式几何模型受困于注意力平方增长（约 300 帧耗 80GB），且缓存只增不减（100 帧后每层 >10⁵ token、约 10GB VRAM）；OVGGT++ 用 FFN 残差幅度打分（前向已算、兼容 FlashAttention）做 SSTC，配合 FCRA（时间锚点 pin + 覆盖驱动锚分配 + 近期帧延迟）稳定保留参考帧；等内存对照证明保护 token 子集贡献甚微，保留参考帧的构成与稳定性才是关键；室内实验在恒定资源包络下精度优于纯 token 级淘汰。

## 研究背景与动机 (Background & Motivation)

- DUSt3R 开创几何基础模型时代：单 transformer 端到端把图像对映射为稠密 3D pointmaps。
- 流式扩展的节省真实但有限——注意力仍平方增长；缓存只增不减，VRAM 爆炸。
- 先前工作（[22]）用 token 级缓存 + Dynamic Anchor Protection（DAP）保护坐标关键 token，改善长程深度一致性。
- 等内存对照的新发现：保护 token 子集贡献甚微，保留参考帧的构成与稳定性才是关键。

## 核心方法与创新点 (Methodology & Innovations)

1. **SSTC（自选择 token 缓存，4.2）**: FFN 残差幅度打分，前向已算、FlashAttention 兼容。
2. **FCRA（帧相干保留）**: 时间锚点 pin + 动态覆盖驱动锚分配 + 近期帧延迟，绘制静态到动态的保留谱系（贡献 2）。
3. **训练-free 恒定成本**: 固定内存与算力包络（贡献 1）。
4. **等内存对照协议**: 区分"token 保护"与"参考帧构成"的贡献。

## 实验设计与结果 (Experiments & Results)

- **瓶颈量化**: 约 300 帧 → 80GB；100 帧后每层 >10⁵ token（约 10GB）。
- **主结果**: 恒定资源包络下，室内重建精度优于纯 token 级淘汰。
- **对照结论**: 保护 token 子集贡献小；保留参考帧构成与稳定性主导精度。

## 局限性与未来展望 (Limitations & Future Work)

- 限于室内实验，室外与大场景未验。
- FCRA 的锚点分配策略（覆盖驱动）依赖启发式，学习式保留未探索。
- 与 DAP 类方法的联合增益不明。

## 学术启发 (Takeaways for My Research)

1. **"保留什么"比"保护多少"更重要**: token 子集保护贡献甚微 vs 参考帧构成主导——对 KV cache 压缩同样成立：保留集的"结构性"（锚点、覆盖、新近）比打分函数的细微改进更关键。
2. **FFN 残差幅度作为免费打分**（前向已算）是实用设计：零开销重要性分数。
3. 等内存对照协议是压缩评估的好习惯：先固定预算再比较策略，避免"更大缓存更好"的平凡结论。
