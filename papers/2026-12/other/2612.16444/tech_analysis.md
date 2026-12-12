# FocalRoute: Where to Focus, What to Preserve for Visual Token Compression in Vision-Language-Action Models

- **arXiv ID**: 2612.16444
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: VLA 模型的任务条件视觉 token 路由：显式细节 + 压缩上下文双分支。
- **一句话总结**: FocalRoute：机器人场景里"看哪"和"留多少"分开做，128 token 仍 97% 成功率且 1.63× 加速。

## 方法要点

1. Visual Token Selector 分支跨视角联合选择任务相关 token；Visual Token Aggregator 分支把所有有效 token 聚成小集合，保留选择区域之外的信息通路。
2. 每步规划按当前观测与指令在视角间重分配固定视觉预算。
3. 离线语义标注校准选择预算并监督 Selector，Aggregator 由动作预测学习。

## 关键结果与一句话评价

LIBERO 上 64/128 token 时 π0.5 成功率 95.60%/97.05%；RTX 4090 端到端延迟 15.57/16.76 ms，对比 512-token 未压缩策略 27.39 ms，加速 1.76×/1.63×。

一句话评价：FocalRoute：机器人场景里"看哪"和"留多少"分开做，128 token 仍 97% 成功率且 1.63× 加速。
