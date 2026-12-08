# GlanceAttn: Glance-Compensated Sparse Attention for Fast and Accurate Video Diffusion

- **arXiv ID**: 2612.08952
- **提交日期**: 2026-12-05（v1，abs 页 Submission history）
- **主分类**: cs.CV（视频 DiT 稀疏注意力 / 补偿机制）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: Glance 补偿的稀疏注意力：把 mean compensation 的切点从零查询移到"知道该看什么的"组查询，修复固定块稀疏注意力的 softmax 分母失真。
- **一句话总结**: GlanceAttn 从理论起点出发——mean compensation 正是被跳块 log-partition 函数在零查询处的一阶 Taylor 展开（块内每 token 等权），精度取决于查询与切点的接近度；相邻查询块共享一个局部组查询（查询均值），以单次精确 softmax（<0.3% dense FLOPs）扫视每个被跳块，汇入 log 权重精确的 Virtual KV；六视频 DiT 上最高 2.51× 加速，较固定块法 PSNR +3.6-8.4 dB，是每模型上最快且最高 PSNR 的稀疏方法，42 项 VBench 中 37 项第一或第二。

## 研究背景与动机 (Background & Motivation)

- 5 秒剪辑达 75,000-119,000 时空 token，全 3D 自注意力平方增长，占去噪时间 50-80%。
- 固定块方法 GPU 快但丢弃被跳块或做无权均值摘要；在线聚类准确但运行时代价侵蚀加速。
- SVG、SpargeAttn 等早期方法直接丢未选中块，扭曲 softmax 分母，高稀疏下质量崩。
- 视频 token 沿 3D Morton 曲线排布，每块是紧凑时空立方体，相邻查询块关注相似的远处区域。

## 核心方法与创新点 (Methodology & Innovations)

1. **一阶展开理论**: mean compensation = 零查询处切平面；GlanceAttn 把切点移到局部组查询，切线更紧（成员邻近）。
2. **Virtual KV**: 组查询单次精确 softmax（<0.3% dense FLOPs）扫视被跳块，池化为 log 权重精确的 Virtual KV。
3. **离线预算分配**: 均匀 top-k 浪费在不敏感头、阈值/top-p 使块数不可预测；GlanceAttn 离线标定 + 静态执行（3.3）。
4. **六模型通用**: 跨骨干、规模、步数一致有效。

## 实验设计与结果 (Experiments & Results)

- **速度**: 最高 2.51× 加速。
- **质量**: 较固定块 PSNR +3.6-8.4 dB；42 项 VBench 中 37 项第一或第二；六模型上均最快且最高 PSNR。

## 局限性与未来展望 (Limitations & Future Work)

- 组查询（查询均值）的切线紧度依赖相邻查询块同质性，异质场景（多物体快速运动）可能退化。
- 离线标定是静态掩码，动态内容自适应未做（对照 FRESH 的在线刷新）。
- 限视频 DiT，图像与 LLM 稀疏注意力的迁移未验证。

## 学术启发 (Takeaways for My Research)

1. **"切点选择"是补偿类近似的核心自由度**: 一阶展开在哪个点展开决定精度——对 KV 摘要/量化中的均值补偿（如 mean-residual、cluster-mean）是普遍启示：切点应对齐使用者的查询分布。
2. **Virtual KV 的 log 权重精确性**保证了 softmax 分母不失真，这是质量-速度双赢的理论根源。
3. 离线标定+静态执行 vs 在线自适应的取舍，是稀疏注意力部署的通用工程权衡。
