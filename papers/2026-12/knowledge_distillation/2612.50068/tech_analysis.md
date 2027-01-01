# Turning Disagreement Into Supervision: Clipped-Token Suppression in On-Policy Self-Distillation

- **arXiv ID**: 2612.50068
- **v1 提交日期**: 2026-12-31（cs.CL）
- **分析级别**: 基础分析（knowledge_distillation）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 无参考解（reference solution）的自蒸馏——如何用教师-学生分歧本身构造监督。
- **一句话总结**: 逐点裁剪（pointwise clipping）把师生分歧转化为监督：分解为被裁 token 的抑制 + 剩余 token 的偏好匹配；在 Shortest Path 中性文本上，只恢复抑制一项即把 Qwen3-4B-Instruct-2507 准确率 +8.4 个百分点（偏好匹配只 +0.5）；学生熵界限制每位置抑制强度；抑制集中于高熵位置，三个程序任务 + 竞赛数学 + OLMo-3-7B-Think 上抑制全面优于掩码，参考解无一致优势。

## 方法要点

1. **分解**：clipped 更新 = clipped-token suppression（压低教师更看好的 token logits）+ preference matching。
2. **熵界**：证明学生熵界定每位置可抑制强度。
3. **定位证据**：token 级分析显示抑制集中于高熵位置；移动/反转简化 top-token 更新会掉精度。

## 关键结果与一句话评价

抑制单独 +8.4 pp vs 偏好匹配 +0.5 pp（Shortest Path）；三程序任务、竞赛数学全面优于 masking。一句话评价："分歧即监督"的机理拆解到位——教师比学生更看好的 token 恰恰是该压制的；自蒸馏摆脱参考解依赖后应用场景大扩张。
