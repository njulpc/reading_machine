# One Rollout Is Enough: Offline On-Policy Distillation for Vision-Language Models

- **arXiv ID**: 2612.21623
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 一次 rollout 的离线 on-policy 视觉蒸馏：免训练反事实重读 + 六事件目标 + 教师离线复用。
- **一句话总结**: R³-OPD：一次 rollout 就够——稀疏六事件视觉目标替代在线重采样，10 基准全最高且省 10.5–11.7× 训练时。

## 方法要点

1. Reread：对每条缓存 rollout 做一次免训练反事实前向（放大图像注意力），定位全分布偏移最大的词汇位置。
2. Redirect：把这些位置上的"重读"分布压缩成六事件目标，显式指定视觉替代方案，替代在线重采样。
3. Reuse：教师离线打分校验一次后卸载，学生跨 epoch 离线训练，训练期零教师推理开销。
4. 洞见：一次 rollout 已对齐 on-policy 前缀，显式重定向稀疏视觉敏感 token 即可替代在线重采样。

## 关键结果与一句话评价

10 个数学推理与视觉理解基准、4B–32B 教师范围内每个基准精度全部最高；训练 GPU 时比在线视觉 OPD 节省 10.5–11.7×。

一句话评价：R³-OPD：一次 rollout 就够——稀疏六事件视觉目标替代在线重采样，10 基准全最高且省 10.5–11.7× 训练时。
