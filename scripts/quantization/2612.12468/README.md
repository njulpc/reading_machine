# Certunda (arXiv:2612.12468) 复现说明

## 论文
Certunda: Certified Rounding for Bit-Identical LLM Inference Across Independent Implementations（v1 提交 2026-12-08）

## 复现内容
在 Qwen3-0.6B 真实线性层权重上验证论文三个机制：
- **A. 顺序敏感性**：BF16 线性层在不同归约顺序（reverse / 不同分块）下产生不同比特，证明"固定执行顺序"类确定性方案的根本局限（论文动机）；
- **B. 认证舍入 toy 版**：FP32 分块累加以 FP64 精确参考为兜底，演示"界内免重算、界外重算"的判定流程，并对比 BF16/FP32/认证舍入与 FP64 参考的数值误差；
- **C. 认证注意力组件**：整数 base-2 running max softmax 在 64/128/512 三种 tiling 下概率不变（tiling 不变性验证）。

## 运行
```bash
/usr/bin/python3 demo.py
```
CPU，约 2 分钟。

## 与论文的差异（诚实声明）
- 论文的误差界来自**经实验验证的硬件分块误差模型**（§4.4），本 demo 用玩具版最坏情况界（`分块数 × chunk × eps_fp32 × max|partial|`）替代，仅演示判定流程；
- 未复现：跨硬件（H100/MI300X）比特一致性、FP64 矩阵单元加速路径、完整 Llama 舍入点清单；
- softmax 整数 base-2 running max 做了教学化简版（直接以连续 max 演示 tiling 不变性，整数化是论文的位级保证手段）。

## 结论
顺序敏感性、认证重算流程、tiling 不变 softmax 三机制在小规模真实权重上均被验证，数值见 run.log。
