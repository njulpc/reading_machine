# Dory2.0 4B: A Looped Language Model That Teaches Itself

- **arXiv ID**: 2612.47240
- **v1 提交日期**: 2026-12-30（cs.CL）
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 循环语言模型的深度蒸馏（depth distillation）——多 loop 的模型当教师、少 loop 的同一 checkpoint 当学生。
- **一句话总结**: Dory2.0 4B 混合 Gated DeltaProduct 与注意力、共享 recurrent 块每 token 应用 1–4 次，用自适应 delta 更新与 loop conditioning 支持单 checkpoint 多计算预算；深度蒸馏后每个 loop 数平均提升（1 loop 收益最大）；13 基准上 loop 1→4 平均 43.3→58.6，媲美近 9 倍总参数模型，输出长度 −44%；末 loop KV 缓存 + 自投机解码达 1.78× 解码吞吐。

## 方法要点

1. **深度蒸馏**：post-training 阶段让多 loop 模型自教少 loop 自己，每个 loop 数都涨。
2. **循环机制**：自适应 delta 更新（学每 token 隐状态每 loop 移动多远）+ loop 位置条件化。
3. **推理效率**：last-loop KV 缓存（注意力 KV 保持 1-loop 大小）+ 自投机解码。

## 关键结果与一句话评价

13 基准：loop 1→4 平均 43.3→58.6，输出长度 −44%；自投机 1.78×；发布 BF16/NVFP4/GGUF 权重。一句话评价："同一权重多深度 + 自蒸馏"是 test-time compute 的参数效率路线代表；BF16/NVFP4/GGUF 三格式发布使其成为低比特推理的现成试验台。
