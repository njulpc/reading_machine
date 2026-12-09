# Think-Budget + No-Rep (arXiv:2612.12635) 复现说明

## 论文
Diagnosing and Fixing Overthinking in Quantized Reasoning Models（华为，v1 提交 2026-12-08）

## 复现内容
Qwen3-0.6B 经 W4 RTN（MSE 裁剪、group=128）量化后，对比四种设置的输出行为：
FP32 / W4 / W4+思考预算提示 / W4+预算+防重复提示。
指标：平均输出 token 数、重复率（最长重复子串占比，token 周期循环的代理）、与 FP32 答案一致率、困惑度。

## 运行
```bash
/usr/bin/python3 demo.py
```
CPU，约 10–15 分钟。

## 与论文的差异（诚实声明）
- 论文诊断对象是 W4A4 的 27B 级推理模型（Qwen3.6-27B / DeepSeek-V4-Flash）的"思考终止符"概率下降；本机 0.6B 无思考模式与终止符结构，用"输出长度 + 重复率"代理思考长度指标；
- 论文免训练配方为思考预算 + 防重复提示，本 demo 复现为 prompt 后缀形式（实现一致）；
- 未测量选择边界 token 概率（需要模型内部干预工具，超出 demo 范围）；
- 论文端到端解码加速 1.31–1.77× 依赖 tensor core W4A4 kernel，本机 CPU 仅报告 token 数变化。

## 结论
W4 量化使重复率从 6.0% 升至 9.2%（论文"量化加剧重复"方向一致）；防重复提示把重复率压回 6.2%≈FP32 水平（部分验证 No-Rep 配方）；思考预算提示在 0.6B 上未缩短输出（该模型无思考模式、对长度指令不敏感）。W4 困惑度 33.82→37.42（Δ+3.59）。数值见 run.log。
