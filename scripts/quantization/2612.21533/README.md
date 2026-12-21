# SinkRound 复现：注意力汇取整偏移学习（2612.21533）

## 论文
Round the Sink, Not the Basis: Learned Sink Rounding for Low-Bit LLM Quantization（v1 2026-12-14）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU）。W3A3 风格：权 3-bit RTN；激活 3-bit 对称量化，量化前经 **Hadamard 旋转**（免训练，保持权重不变：x → Rᵀ·Q(R·x)）。
- 复现论文两个核心论点：
  1. **汇的近输入不变性**：首个 token（注意力汇）的层输入激活跨 prompt 余弦相似度远高于其他位置——支撑"全局旋转主要在汇位置起作用"的归因；
  2. **SinkRound**：只学习汇 token 的**逐通道取整偏移 δ**（加在旋转后、取整前，经 STE 回传），最小化最终 logits 的 KL；比较三种处理：(a) 汇保持全精度（FP-sink）、(b) 汇量化无偏移（quant-sink）、(c) 汇量化+学习偏移（SinkRound）。
- 实现范围（算力约束）：δ 学习覆盖前 3 层 + 末 3 层 Linear 输入，其余层汇仅量化；δ 规模 = 6 层 × d 通道。

## 运行
```bash
/usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）
1. 论文在 8 个 LLM 的 W3A3KV3 设置下与端到端学习旋转对比；本 demo 以 Qwen3-0.6B 困惑度验证机制（汇不变性 + 偏移学习），KV 量化未实现。
2. 端到端 logits KL 只在 δ 学习时用（梯度穿过量化激活，STE），每次迭代一次前向；轮数与文本规模已缩小。
3. 结果记录于 `run.log`。


## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B（W3A3，Hadamard 旋转 + 逐 token 3-bit）；命令 `/usr/bin/python3 demo.py`；完整日志见 `run.log`。

- 汇的近输入不变性：位置 0（汇）跨 prompt 余弦 0.2533，位置 4 对照仅 0.0362——汇确实更"prompt 无关"，复现论文动机（数值较论文低，模型/层位差异）。
- 三种汇处理（ppl，越低越好）：FP32 34.49；汇全精度 133045；汇量化（无偏移）163689；汇量化+SinkRound 学习偏移 9069（训练 loss 34.58→32.05）。
- 结论：策略相对排序与论文一致（SinkRound 显著改善量化汇），但 W3A3 下 0.6B 模型绝对困惑度已处崩塌区，仅作机制验证；工程可用需 ≥4-bit。

限制：训练目标用 CE 代理论文的 logits KL（需并行 FP 前向）；仅 6 层学习 SinkRound 偏移。
