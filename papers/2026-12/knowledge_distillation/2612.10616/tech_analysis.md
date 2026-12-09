# JoyInside-Perception-VL: Two-Stage Predictive-Encoder Self-Distillation for Codec-Based Video-Language Models

- **arXiv ID**: 2612.10616
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.CV（视频 VLM 预测式 token 压缩 / 自蒸馏）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 视频 VLM 逐帧独立编码引入大量冗余视觉 token；JoyInside-Perception-VL 用 codec 式预测编码——参考帧保留原生 token，预测帧用紧凑的"运动+预测残差"token 表示。
- **一句话总结**: 以全帧 Qwen3.5-9B 为教师（SFT+GRPO 训练），学生继承冻结骨干，两阶段自蒸馏只更新预测编码器（P-tokenizer）：Stage A 对齐预测帧边界处末层 hidden 与教师对应帧边界状态，Stage B 蒸馏教师 next-token 分布并最小化标注答案交叉熵；九个基准中七个学生精度与教师差距在 1pp 内，视觉 token 减少 84.23%。

## 方法要点

1. **Codec 式视觉表示**：参考帧原生 token + 预测帧紧凑残差 token，捕捉短动作与状态转变等细微变化。
2. **冻结骨干的两阶段自蒸馏**：只训练 P-tokenizer——先隐状态对齐（无问答标注可用），再分布蒸馏 + 答案 CE（有标注时）。
3. **机制验证**：固定参考帧与 token 数，把预测 token 换成其他视频的会破坏运动相关问题精度（远高于静态问题），证明预测 token 确实携带时序信息。

## 关键结果与一句话评价

- 9 个视频理解基准中 7 个学生与教师差距 ≤1pp；1200 例评测中视觉 token 减少 84.23%；同 token 预算下加权总分比最强压缩基线高 3.04pp。
- **一句话评价**：自蒸馏 + 冻结骨干把训练成本压到只训 tokenizer，是工程上极省的视频压缩路线；"换视频破坏运动问题"的对照实验设计尤其干净。
