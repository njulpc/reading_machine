# Recovery, Transfer and Forgetting with On-Policy Distillation

- **arXiv ID**: 2612.13544
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.CL（OPD 继承机制实证研究）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: OPD 已成为后训练核心工具（模型合并、小模型训练），但学生究竟从教师继承了什么、未蒸馏域能力如何变化，缺乏严格实证。
- **一句话总结**: 在 two model families × three domains × RL/SFT teachers × 单/多教师设置的实验中定义三个量——蒸馏域 recovery、未见过域 transfer、双不覆盖域 forgetting：学生恢复教师专长 >95%；未见一题也显著（部分）继承教师其他域专长；无系统性遗忘；recovery 很早达到且持续，transfer 随步数增长，延长训练不引发遗忘；结论：OPD 样本高效且稳健，可安全扩展。

## 方法要点

1. **三量框架**：recovery/transfer/forgetting 的可操作定义与对应测试集构造。
2. **多维对照**：模型家族、领域、教师类型（RL vs SFT）、单/多教师、跨规模蒸馏。
3. **训练动态刻画**：recovery 早达平台、transfer 持续增长、长训不遗忘。

## 关键结果与一句话评价

- recovery >95%；transfer 显著但部分；无系统遗忘；多教师、SFT 教师、跨规模设置下结论一致。
- **一句话评价**：给 OPD 的"免费午餐"程度划出定量边界——大部分能力可恢复且不外溢遗忘，这对制定蒸馏数据混合策略与训练预算有直接参考。
