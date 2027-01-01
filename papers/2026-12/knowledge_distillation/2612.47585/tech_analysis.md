# Recovering Pruned MoEs by Adapting Expert Outputs

- **arXiv ID**: 2612.47585
- **v1 提交日期**: 2026-12-30（cs.LG 主分类，交叉 cs.CL）
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 剪枝后 MoE 的固定预算恢复——把预算花在专家输出（通道尺度或 rank-one 修正）还是路由器上。
- **一句话总结**: 用 next-token 知识蒸馏学习每保留专家一个通道尺度或 rank-one 修正并合并进权重；两者在所有配对运行中都优于路由器蒸馏，OLMoE 上 Rank-one KD 比 Router KD 在 held-out GSM8K 高 20.9 个百分点。

## 方法要点

1. **参数匹配**：每专家一个向量，参数量与路由器匹配，比较公平。
2. **通道尺度 vs rank-one**：两种专家输出更新形式，均合并进专家权重后推理零额外开销。
3. **蒸馏目标**：next-token KD，学习率单独调；Qwen3 推荐 Channel KD（简单），OLMoE 推荐 Matched LoRA（更准）。

## 关键结果与一句话评价

三个重度剪枝模型上 GSM8K/SVAMP 所有配对运行中专家输出更新均胜过 Router-only KD；OLMoE Rank-one +20.9 pp。一句话评价：恢复预算"花在专家输出比花在路由器更值"是反直觉且证据充分的结论——剪枝损失主要在网络函数而非路由函数；对压缩后修复有普遍参考价值。
