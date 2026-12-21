# One Set, Every Step: Horizon-Resolved Token Pruning for Vision-Language-Action Models

- **arXiv ID**: 2612.21026
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Computer Vision and Pattern Recognition (cs.CV)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: 面向动作块 VLA 模型的免训练时域（horizon-resolved）视觉 token 剪枝。
- **一句话总结**: HorizonPrune：面向动作块的逐步覆盖剪枝，免训练拿到 1.47× 提速且成功率不降。

## 方法要点

1. 分析发现：视觉相关性在相邻未来步之间高度相似、随步距增大而衰减，全局共享排名会遗漏步专属高相关 token。
2. FAC（未来动作覆盖选择）：保留全局重要核心，贪心补选互补 token 以在固定预算下降低逐步覆盖赤字。
3. RGCR（风险触发候选刷新）：风险触发密集关键帧传播，防止候选过早丢失，稳定低风险期可更早剪枝。
4. CFER（跨帧证据重验证）：把历史补偿证据与当前帧 token 匹配，临时保护匹配候选供 FAC 复核。

## 关键结果与一句话评价

LIBERO/SimplerEnv 上分别以 1.47×/1.45× 推理提速且平均成功率不降，Transformer 骨干 FLOPs 降至未剪枝的 30%；剪枝开销 5.44 ms，而 LLM+控制延迟减少 40.90 ms；真实机器人上 1.62× 策略推理提速且任务成功率相当。

一句话评价：HorizonPrune：面向动作块的逐步覆盖剪枝，免训练拿到 1.47× 提速且成功率不降。
