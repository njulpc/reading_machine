# 复现：Where Precision Matters: Selection-Regret Learning for Quantized SAM 2（2612.36310）

## 论文方法
选择型模型的量化失败是"硬选择退化"（8-bit 选择即崩）而非候选质量退化；教师相对选择后悔目标只惩罚量化选择器相对 FP 教师额外损失的选择质量；联合学习权重与逐层位宽。

## 本目录实现
LLM 迁移：硬选择 = 下一 token argmax，候选质量 = top-5 重叠；逐层 W8/W4/W2 扫描（论文受控精度扫描的类比）；两种敏感度（top-1 一致率损失 = 选择后悔 vs logits MSE = 传统质量信号）各驱动平均 3-bit 分配。

## 运行方式
```bash
/usr/bin/python3 demo.py
```
环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6），模型 Qwen/Qwen3-0.6B（HF 缓存）。所有量化为假量化（数值被真实约束到量化网格上再参与计算），与 packed-int kernel 数值等价。

## 实际运行结果
FP32 基准困惑度 = 34.4876（内置 8 条评估短文本）
- 后悔信号分配 PPL 38.30、top-1 一致率 0.807 全面优于传统 MSE 信号分配（46.35 / 0.756）——选择导向的位分配确实保护了决策接口
- 诊断扫描（results.json diag 字段）：选择指标与质量指标的分离趋势已记录
- 均匀 3-bit 在本小设定下仍最好（37.70/0.820）——分配粒度粗时的诚实对照

## 复现限制（诚实声明）
LLM top-1 选择是 SAM2 predicted-IoU 头机制的类比；位宽联合学习简化为敏感度贪心；视频传播的深度累积效应未覆盖。

原始输出见 `run.log`，结构化结果见 `results.json`。
