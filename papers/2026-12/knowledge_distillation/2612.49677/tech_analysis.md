# Overthinking Contagion Collapse: Finite-Budget Thinking-Mode Distillation Failure and Zero-Teacher RL Recovery

- **arXiv ID**: 2612.49677
- **v1 提交日期**: 2026-12-31（cs.CL）
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 短视界有限预算思维模式蒸馏的失败审计——把啰嗦的 4B 思维教师蒸馏到 0.6B 小模型会发生什么。
- **一句话总结**: 在 Qwen3 0.6B–8B 上审计 <12% epoch、1k–4k token、严格 think 标签的 on-policy 蒸馏，发现 Overthinking Contagion Collapse：token 级 Exact-RKL 把 0.6B 的 MATH-500@2048 打掉 18–22 个百分点（跨 Reverse-KL/Forward-KL/JSD/过滤 OPD 全部成立），未闭合截断从 55.0% 升到 77.2–81.2%；固定前缀探针发现闭合前犹豫激增 3.97–4.63 倍；纯非思维答案区 RKL 避免崩溃，零教师长度感知 RL（Budget-GRPO）把 0.6B/1.7B 的 MATH@2048 提升 +15.8/+23.9 个百分点。

## 方法要点

1. **失败归因**：截断溢出（truncation spillover）是 OOD IFEval 损失主因，主层审计 + fixed-prefix 探针定位。
2. **稳健性检验**：崩溃跨更长视界、LR/KL 阻尼、float64 Stop-Shield、官方采样温度、Forced-think、8B→1.7B 迁移全部存活。
3. **零教师修复**：Budget-GRPO 与 SelfSup-Budget-GRPO（无验证器、无真值）恢复性能且保持 OOD IFEval。

## 关键结果与一句话评价

0.6B：−18~22 pp，截断 55.0→77.2–81.2%；Budget-GRPO +15.8 pp（0.6B）、+23.9 pp（1.7B）；SelfSup 版 49.0% vs 49.2%。一句话评价：思维蒸馏的失败模式（犹豫传染 + 截断溢出）诊断详尽，且证明"问题在思维区监督而非蒸馏本身"——非思维区 RKL 与零教师 RL 都能绕过；对推理模型压缩蒸馏有直接避险价值。
