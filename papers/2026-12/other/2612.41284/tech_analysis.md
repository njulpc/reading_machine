# AXEL: Axial Attention with Centered Linear Compensation for Efficient Video Diffusion

- **arXiv ID**: 2612.41284
- **提交日期**: 2026-12-25（v1，abs 页 Submission history，2026-12-25 01:16）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-28
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要，未读全文；具体数值以摘要声明为准。

## 核心速览

- **研究主题**: 视频扩散的近线性注意力：轴向分解 + 低秩全局补偿，消除局部窗口伪影并保住分辨率外推。
- **一句话总结**: AXEL 的 WHT 分支把 3D 自注意力分解为宽/高/时间三轴一维 softmax 注意力做视频级信息传播，并行的 Centered Linear 分支提供低秩全局交互补偿轴向分解的表达力损失；配套 Short-Rollout Distillation（SRD）改进少步模型质量——端到端最高 92× 去噪加速（对 50 步稠密基线），单张 H800 上 5 秒内完成 Wan 2.1-14B-480p 去噪。

## 方法要点

1. **双分支注意力**：WHT 轴向分支（近线性复杂度、无网格伪影）+ Centered Linear 低秩全局补偿分支。
2. **Short-Rollout Distillation**：在短学生 rollout 访问的状态上对齐师生去噪预测，为 DMD 提供更好的初始化。
3. **分辨率外推保持**：轴向分解不引入局部窗口边界，外推不降质。

## 关键结果与一句话评价

- 最高 92× 端到端去噪加速且生成质量与分辨率外推能力保持；Wan 2.1-14B-480p 单 H800 <5 s。
- **一句话评价**: 轴向分解+低秩补偿是线性注意力的可靠工程配方，SRD 对少步蒸馏初始化的改进与主线正交互补，92× 是本窗口最大加速数字。
