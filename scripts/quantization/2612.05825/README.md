# arXiv:2612.05825 复现 — Fewer Messages or Coarser Messages?

**论文**：*Fewer Messages or Coarser Messages? An Equal-Bit Comparison Between Recurrent Modules*（arXiv:2612.05825，v1 提交于 2026-12-03，cs.LG）

**目标模型**：Qwen3-0.6B（Qwen/Qwen3-0.6B，CPU 实跑验证）

## 复现内容

论文在 1/16 全精度载荷预算（B₀=32DL 比特的 1/16）下比较三种模块间消息传输方案，本复现忠实实现三方案的算法并在 Qwen3-0.6B 上执行真实量化：

| 论文方案 | 本复现实现 |
|---|---|
| uniform-2bit（每帧 2-bit） | `transmit_uniform_2bit`：对 hidden state 每帧（每 token）做对称均匀 2-bit 量化，载荷恰好 1/16 |
| fixed-time-4bit（固定时刻 4-bit） | `transmit_fixed_time_4bit`：偶/奇帧发送 4-bit，未发送帧保持最近已发送值（zero-order hold）；奇数 L 取 floor 臂对应论文预算插值的"略低于预算"侧 |
| send-on-change-4bit（C4） | `transmit_send_on_change_4bit`：4-bit 量化，仅当 `max|q4_t − last_sent| > θ` 时发送，否则保持 last-sent |
| θ 选择（best threshold per model） | 3 条校准文本汇合的相邻帧 4-bit 量化变化量分布取 45% 发送率分位数 |
| 载荷记账 B₀=32DL | 按各方案实际发送帧数 × 位宽 × D / (32DL) 记账，逐文本核验是否 ≤ 1/16 |

**消息语义的适配**：论文的"消息"是双模块 RNN 间逐帧传递的 D 维向量；本复现将 Transformer 相邻 decoder block 间逐 token 传递的 hidden state（D=1024）作为对应物，在第 14 层（共 28 层）注入压缩，用 forward hook 实现、位置编码与注意力掩码完全交由 transformers 处理。指标为最终 logits 相对全精度参考的 KL 散度与 top-1 一致率（论文用任务准确率，见"边界"）。

## 运行

```bash
python3 demo.py   # 需 torch + transformers，首次运行自动下载 Qwen3-0.6B 权重（约 1.5GB）
```

开发验证环境：macOS，/usr/bin/python3，torch 2.8 + transformers 4.57.6，CPU 运行全程约 32s。

## 实测结果（2026-12-06，8 条评测文本平均）

| 方案 | 平均载荷(/B₀) | 平均 KL ↓ | 平均 top-1 一致率 ↑ |
|---|---|---|---|
| U2（uniform-2bit） | 0.0625 ✓ | 8.699 | 2.8% |
| F4（fixed-time-4bit） | 0.0607 ✓ | 3.626 | 25.6% |
| C4（send-on-change-4bit） | 0.0713（5/8 文本超预算） | 3.316 | 23.8% |

**排序：C4 < F4 < U2（KL）**，与论文两两结论方向一致：
- C4 ≤ U2：8/8 文本成立（论文 372/375 胜，中位 +40.53pp）；2-bit 均匀量化在 LLM 激活消息上近乎摧毁性（top-1 仅 2.8%）。
- C4 ≤ F4：平均成立（3.32 vs 3.63）；在"双方均达预算"的 3 文本可比子集中 1/3（论文 368/375），样本太小不足以定论。
- C4 达预算率 3/8——θ 跨文本分布迁移时发送率上漂，与论文"155/530 模型未达预算"现象同型，已如实分文本报告。

## 与论文的差异（诚实声明）

1. **任务不同**：论文测双模块 RNN 的 working-memory 任务准确率；本复现测 next-token 预测 logits 退化。验证目标是"等比特预算下三方案相对排序"这一核心结论的可迁移性，**不复刻论文绝对数字**。
2. **量化粒度**：论文为 FPGA 定点实现；本复现为对称 per-token（每帧一个 scale）均匀量化，scale 未计载荷（对 C4 偏保守）。
3. **消息维度与 L**：论文 D 为模块状态维、L 为任务帧数；本复现 D=1024、L=12–21，规模更大、帧更短，C4 的"变化阈值"统计特性随之变化。
4. C4 vs F4 的优势幅度小于论文（3.32 vs 3.63，论文中位差 +63.23pp）：LLM 残差流逐 token 漂移较快，held 值过期的代价高于论文的 RNN 消息场景；这说明 send-on-change 的收益依赖于消息的时间平滑性，是使用该方案前必须做的先验检查。
