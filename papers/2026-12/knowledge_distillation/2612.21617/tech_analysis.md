# Beyond Teacher Preference: Adapting On-Policy Distillation to Student Capability

- **arXiv ID**: 2612.21617
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Artificial Intelligence (cs.AI)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 按学生能力自适应的 OPD：以学生续写结果做不确定感知的目标纠偏（SCOUT-OPD）。
- **一句话总结**: SCOUT-OPD：教师偏好不总是对的——按学生续写结果只纠偏 0.004% token，Pass@8 涨 2.95–4.66 点且省 2–7.6× 成本。

## 方法要点

1. 实证发现：教师最高排名 token 并非总是好学习目标，低排名教师 token 有时表现更好——尤其出现在学生高熵且师生 KL 低的前缀处。
2. 在选定前缀处，用学生续写结果估计 continuation 成功率，把教师目标分布向成功率更高的 token 倾斜。
3. 高效实现：只纠偏约 0.004% 的 token。

## 关键结果与一句话评价

Qwen3-8B 教师带 0.6B/1.7B/4B 学生，macro Pass@8 分别 +2.95%/+4.20%/+4.66%（对 vanilla OPD，六个数学推理基准）；视觉推理基准（MathVista、MathVerse、DynaMath）同样提升；训练成本比三个结果纠正 OPD 基线低 2.0–7.6×。

一句话评价：SCOUT-OPD：教师偏好不总是对的——按学生续写结果只纠偏 0.004% token，Pass@8 涨 2.95–4.66 点且省 2–7.6× 成本。
