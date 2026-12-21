# FH-MFQ 复现：Fisher-Hessian 混合格式量化（2612.20546）

## 论文
Fisher-Hessian Based Mixed-Format Quantization（v1 2026-12-13）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU，float32 假量化）。
- 复现算法：对 4-bit 权重量化，在**通道级**为每个输出通道选择 INT4（均匀）或 FP4(E2M1)（非均匀）格式：
  1. 校准集一次前向+反向，采集每层 Linear 的输入激活二阶矩 `H = E[xxᵀ]` 与输出梯度二阶矩对角 `F = diag E[(∂L/∂y)²]`；
  2. 通道 c、格式 f 的 Fisher 加权失真：`d(c,f) = F_c · Δw_c H Δw_cᵀ`（Fisher 加权 Hessian 的对角/能量近似）；
  3. 每通道选 `argmin_f d(c,f)`，混合量化后评估。
- 比较：FP32、纯 INT4、纯 FP4(E2M1)、FH-MFQ 混合；报告混合格式比例与困惑度。

## 运行
```bash
/usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）
1. 论文在 LLaMA-2/LLaMA-3 上以困惑度与 zero-shot 评测、并接入 GPTQ 补偿管线；本 demo 以 Qwen3-0.6B + RTN 网格量化验证"格式选择准则"本身（论文称该模块即插即用、与补偿正交）。
2. "Fisher 加权 Hessian"取对角能量近似（`F_c × Δw_c H Δw_cᵀ`），完整矩阵版需逐通道求解，算力不允许；该近似保留了"重要性×输入分布耦合"两项因子。
3. 结果记录于 `run.log`。


## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B（W4 组 128 假量化）；命令 `/usr/bin/python3 demo.py`；完整日志见 `run.log`。

- FP32 困惑度 34.4876；纯 INT4 加权失真 0.0357、困惑度 90.23；纯 FP4(E2M1) 失真 0.5703、困惑度 10518.99；FH-MFQ 混合失真 0.0123、困惑度 73.97（INT4 通道 468109 个、FP4 通道 27891 个，约 94% 通道判为 INT4 更优）。
- Fisher-Hessian 格式选择有效：混合格式比纯 INT4 困惑度低 16.3，且远优于纯 FP4。

限制：未接入 GPTQ 误差补偿（论文完整管线）；失真为对角能量近似而非完整 Fisher-Hessian 矩阵。
