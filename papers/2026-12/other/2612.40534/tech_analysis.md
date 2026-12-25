# TokenBox: Reusing Vision Tokens for Fast and Efficient VLM Serving

- **arXiv ID**: 2612.40534
- **提交日期**: 2026-12-24（v1，abs 页 Submission history，2026-12-24 15:57）
- **主分类**: Distributed, Parallel, and Cluster Computing (cs.DC)
- **分析日期**: 2026-12-26
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要（abs 页）撰写；摘要未覆盖的数值与细节已逐条注明"需查全文"，未做任何编造。

## 核心速览

- **研究主题**: VLM 服务的视觉 token 复用：多用户/多 agent 场景频繁重读同一视频帧，缓存复用视觉 token 降本。
- **一句话总结**: 视频理解服务中不同请求常重读同一帧，TokenBox 缓存并复用视觉 token，免去重复视觉编码以加速 VLM 服务。

## 方法要点

1. 观察：跨请求的视觉 token 高度重复；
2. 方法：视觉 token 缓存复用系统；
3. 场景：多并发视频 agent 服务。

## 关键结果与一句话评价

基于摘要：吞吐/延迟改善；数值需查全文。一句话评价：服务层 token 复用，与视觉 token 压缩正交互补。
