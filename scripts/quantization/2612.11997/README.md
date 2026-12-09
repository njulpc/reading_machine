# How Compression Breaks Long CoT (arXiv:2612.11997) 复现说明

## 论文
How Compression Breaks Long Chain-of-Thought Reasoning（v1 提交 2026-12-07）

## 复现内容
Qwen3-0.6B 上缩小复现论文诊断框架：
- 配置：FP32 / RTN 3-bit 未校准 / 3-bit MSE 校准裁剪（GPTQ 校准的 CPU 代理）/ RTN 4-bit MSE 校准；
- 任务：8 个 CoT 型数学问题，贪心解码，预算 96 tokens；
- 指标：不终止率（顶到预算）、循环型失败率（末段 token 周期检测）、平均 token 数、答案可得率、困惑度变化；
- 干预：因果循环检测器（检测周期即截断），对比 token 节省与答案可得率。

## 运行
```bash
/usr/bin/python3 demo.py
```
CPU，逐 token 生成（96 步 × 32 prompt-token × 8 题 × 4+1 配置），约 20–40 分钟。

## 与论文的差异（诚实声明）
- 论文覆盖 3 家族 6 个推理模型 × 84 压缩×任务组合，本 demo 单模型 4 配置 × 8 题——绝对数值不可比，只验证"3-bit 退化更显著、校准优于未校准、检测器省 token"的趋势方向；
- 论文的 GPTQ 3-bit 用真实 Hessian 校准，本机 CPU 用 MSE 裁剪作代理（README 与论文一致指出校准改变失败形态）；
- 论文强迫作答/检测器以少 29–64% token 逼近其精度，本 demo 用"答案可得率"作轻量代理；
- 无 llama.cpp kernel 实测（论文含 1-bit 全不终止的真实 kernel 对照）。

## 结论
0.6B 上定性复现了论文核心结论：(1) 3-bit 未校准的循环型失败 signature——8/8 题出现 token 周期循环（FP32 仅 1/8）；(2) 校准（MSE 代理）把循环率降到 88% 但答案可得率从 100% 崩到 38%（漂移型失败）；(3) 4-bit 校准是地板：循环率回到 FP32 水平（12%）、答案可得 100%、困惑度 Δ+3.59；(4) 因果循环检测器"检测即截断"把平均生成从 96 tokens 降到 14（节省 85%）且答案可得率保持 100%。绝对数值与论文 6 模型 84 组合不可比（见"差异"节），趋势方向全部一致，数值见 run.log。
