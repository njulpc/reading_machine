# Lock the Start, Soften the Rest: Split-Position Knowledge Distillation for Input-Free Continual Learning

- **arXiv ID**: 2612.14931
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.LG
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 输入无关持续学习的分位置知识蒸馏
- **一句话总结**: SPKD：锁定首 token、软化续写的分位置蒸馏，8B 规模 input-free 持续学习达 73.22% 精确匹配。

## 方法要点

1. 严格 input-free 协议：只存任务 prompt 与紧凑输出原型，存储全部意图标签仅需 1.73 KiB。
2. 发现位置不对称性：无关当前文本会重排教师首 token 偏好，而给定答案前缀会把深层注意力从输入移开——续写梯度方向仍有用但范数在输出因子处不成比例增长。
3. SPKD 据此锁定首 token 概率保护早期任务，软化续写位置的监督。

## 关键结果与一句话评价

8B 规模下达 73.22% 精确匹配率，任务累积下明显优于均匀蒸馏。

一句话评价：SPKD：锁定首 token、软化续写的分位置蒸馏，8B 规模 input-free 持续学习达 73.22% 精确匹配。
