# 复现：Where Low-Bit VLA Policies Fail: Layer Isolation and Conditional Recovery（2612.35884）

## 论文方法
配对闭环 episode 下的层隔离（逐层量化测损伤）与条件恢复（保该层 FP、量化其余测收益）是两个不同问题；VLA 中敏感度高度集中于个别投影层。

## 本目录实现
LLM 迁移协议：前 12 个 Linear，对称 per-channel W4（对应论文 rounding 设定）；层隔离 = 逐层量化测校准损失增量；条件恢复 = 保护隔离 Top-1 层 vs 保护隔离末位层的对照。

## 运行方式
```bash
/usr/bin/python3 demo.py
```
环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6），模型 Qwen/Qwen3-0.6B（HF 缓存）。所有量化为假量化（数值被真实约束到量化网格上再参与计算），与 packed-int kernel 数值等价。

## 实际运行结果
FP32 基准困惑度 = 34.4876（内置 8 条评估短文本）
- 保护隔离损伤最大的层（mlp.down_proj 类）恢复 43.2% 的全量化损伤（3.18→3.14）
- 保护隔离损伤最小的层反而更差（−4.6%）——"隔离损伤排序"与"保护收益"相关但不等价，正是论文"两个协议回答不同问题"的 LLM 版印证
- 损伤高度集中：Top-1 层损伤 0.028 约为末位层（0.0004 级）的两个数量级——与论文"敏感度集中于个别投影层"一致

## 复现限制（诚实声明）
LLM 文本损失替代 VLA 闭环成功率（无配对 episode、无真实机器人）；W4 仅一种位宽；仿真量化。

原始输出见 `run.log`，结构化结果见 `results.json`。
