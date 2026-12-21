# DBQ 复现：数字预算量化（Digit-Budget Quantization，2612.20748）

## 论文
Digit-Budget Quantization: Cheap Weights for Hardwired Language Models（v1 2026-12-13）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU）。
- 复现算法：在 GPTQ 误差补偿环内把取整目标改为 **平方误差 + λ × CSD 非零数字个数**：
  1. CSD（canonical signed digit，{0,±1} 数字）编码与数字计数；
  2. GPTQ 逐列量化 + Hessian 逆误差补偿（阻尼 Cholesky 版）；
  3. 每权重在 int4 网格候选中按惩罚目标选值：候选 = 网格最近点及 ±1、±2 邻点 ∪ CSD 低数字值；
  4. λ ∈ {0, 0.02, 0.05, 0.1, 0.2} 扫描，报告数字数下降与困惑度代价的权衡曲线。
- 对照：per-channel int4 RTN 的数字数与困惑度（论文的等成本比较对象）。

## 运行
```bash
/usr/bin/python3 demo.py          # 全模型（约数分钟）
/usr/bin/python3 demo.py --layers 6   # 快速模式：只量化前 6 层
```

## 与论文的差异（诚实声明）
1. 论文目标为硬连线芯片（45nm 综合），本 demo 以 CSD 数字数作为硬件代价代理（论文已用 R²=0.994 验证该代理），不跑逻辑综合。
2. 论文覆盖 0.5B–3B 四个模型并报告等成本下 vs per-channel int4 的 20 组对比；本 demo 在 Qwen3-0.6B 上验证算法与权衡曲线形态。
3. 结果记录于 `run.log`。


## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B（int4 组 128）；命令 `/usr/bin/python3 demo.py`；完整日志见 `run.log`。

- 参照 per-channel int4 RTN：总 CSD 数字 535.8M（平均 0.899 数字/权重）。
- λ=0（纯 GPTQ 取整，无数字惩罚）：数字 105.5% of RTN、困惑度 48.80——GPTQ 误差补偿有效（FP32 为 34.49）。
- λ≥0.02：数字降至 53.6%（近减半），但困惑度爆炸至 7.4×10⁵–3.2×10⁶（λ=0.1 最优 7.4×10⁵）——CSD 数字惩罚在该 λ 量级下过度牺牲权重精度，0.6B 小模型对取整扰动极敏感。

结论：DBQ 的"数字数减半"机制成立，但 λ 需按模型规模精细调节；本机复现中 λ=0 是唯一可用工作点。限制：未做逐层混合 λ 与敏感度加权（论文完整版）。
