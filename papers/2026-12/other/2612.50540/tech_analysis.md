# BB-GRPO: An Uncentered Brevity Bonus for Chain-of-Thought Compression

- **arXiv ID**: 2612.50540
- **v1 提交日期**: 2026-12-30（cs.LG）
- **分析级别**: 基础分析（other，CoT 长度压缩 RL）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 推理模型 CoT 过长推高推理成本，而 L-GRPO 等长度感知变体把长度信号居中，强压缩下长但正确的轨迹拿负 advantage 掉精度。
- **一句话总结**: BB-GRPO 给正确轨迹（即使组内有错误轨迹）加非负、非居中的 brevity bonus，大小与"比组内最长正确轨迹短多少"成比例，单一系数加权；bonus 与 policy loss 只在推理 token 上计算；Qwen3.5-4B + LoRA、8,192-token 预算下 MATH-500 从 50.0% 升至 91.6–93.2%，中位推理长度 7,475 降到 508–534 token，比 DDCA 规则短 2.7 倍且准确率高 2.6–4.2 分。

## 方法要点

1. **非负非居中 brevity bonus**：正确轨迹永远不因长度受罚。
2. **组内相对比较**：bonus 与组内最长正确轨迹的差距成比例，单系数控制强度。
3. **推理 token 限定**：bonus 与 loss 均只算 reasoning token，减小更新噪声。

## 关键结果与一句话评价

MATH-500 50.0%→91.6–93.2%，中位长度 -93%；对照字面 L-GRPO 公式 150→200 episode 时精度 90.2%→70.8%。一句话评价：对居中长度奖励的失败模式诊断准确，修正极简且收益巨大，是 CoT 压缩 RL 的实用改进。
