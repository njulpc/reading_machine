# DriveDistill: A Unified Distillation Framework for Real-Time Autonomous Driving with Vision-Language-Action Models

- **arXiv ID**: 2612.21380
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 实时自动驾驶 VLA 统一蒸馏：时间敏感动作预测与事后语言生成解耦。
- **一句话总结**: DriveDistill：动作与语言解耦蒸馏让自动驾驶 VLA 实时化（17.48 ms/帧）且驾驶分仅低 0.67。

## 方法要点

1. 核心解耦：时间关键的动作预测走轻量学生直接出动作，语言推理作为可选的事后（post-hoc）生成，避免语言推理阻塞控制回路。
2. 统一框架跨两种结构迥异的 VLA（SimLingo 与 OmniDrive）验证通用性。

## 关键结果与一句话评价

SimLingo/OmniDrive 视觉-语言推理分别提速 4.5×/8.1×；纯视觉驾驶相对全教师推理最高提速 60.4×/12.3×；Bench2Drive 上蒸馏的 SimLingo 视觉驾驶得分 87.08（教师 87.75），达 17.48 ms/帧实时；nuScenes 上 OmniDrive 学生保持有竞争力的规划性能且语言评论质量提升。

一句话评价：DriveDistill：动作与语言解耦蒸馏让自动驾驶 VLA 实时化（17.48 ms/帧）且驾驶分仅低 0.67。
