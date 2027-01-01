# DChord: Schema-Aware Speculative Decoding for Structured Generation

- **arXiv ID**: 2612.49951
- **v1 提交日期**: 2026-12-31（cs.AI）
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 结构化生成（信息抽取、工具调用、动作指令）的投机解码——schema 决定的结构 token 不需要预测，为其分配预测位置是浪费。
- **一句话总结**: DChord 的 PairDraft 只预测字段值与结束标记（由解码状态编码器按当前解码位置条件化），pair 状态机在预测边界注入 schema 决定结构；PairCut 在并发服务中把结构 token 视为确定，验证决策只针对值；Qwen3.5-4B/Qwen3.6-35B-A3B/Gemma4-12B 四任务并发 16 下比自回归最高 3.63× 吞吐、比最强投机基线高 1.63×。

## 方法要点

1. **PairDraft**：只草拟字段值 + 结束标记，状态机注入结构。
2. **PairCut**：并发验证时结构 token 免验证，接受长度增加而目标延迟增加可忽略。
3. **状态编码器**：按解码位置条件化草稿预测。

## 关键结果与一句话评价

并发 16：最高 3.63× AR、1.63× 最强投机基线。一句话评价：把 schema 从"要预测的 token"变成"免费的结构先验"是结构化工作负载的正确抽象；对 agent/机器人等高结构化场景有直接加速价值。
