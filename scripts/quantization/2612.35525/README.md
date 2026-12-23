# 复现：TRACER: Temporal Response-Aware Calibration for Quantized Causal World Models（2612.35525）

## 论文方法
因果世界模型 K/V 量化的后校准：用"未来 chunk 注意力输出对缓存通道扰动的响应"（因果注意力敏感度）分配有限低秩预算，自生成量化轨迹上两遍闭式校准。

## 本目录实现
Qwen3 自回归注意力（因果传播的最小场景）：捕获第 3 层 K/V，per-channel INT4 等价 fake 量化；敏感度 = 未来位置注意力权重 × 误差幅值（GQA 扩展后）；低秩补偿 = 加权误差 SVD top-r + 岭回归闭式校准；对照均匀低秩。

## 运行方式
```bash
/usr/bin/python3 demo.py
```
环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6），模型 Qwen/Qwen3-0.6B（HF 缓存）。所有量化为假量化（数值被真实约束到量化网格上再参与计算），与 packed-int kernel 数值等价。

## 实际运行结果
FP32 基准困惑度 = 34.4876（内置 8 条评估短文本）
- 低秩补偿把加权误差从 1.0 降到 0.517（r=8），机制有效
- 本设定下敏感度 max/min 仅 1.3（短文本注意力平坦），敏感度加权≈均匀——如实记录
- 验证了"未来查询权重加权误差"的校准方向与论文一致

## 复现限制（诚实声明）
单层验证；短文本（27 token）导致注意力分布平坦、敏感度对比度低；未覆盖多 chunk 去噪轨迹。

原始输出见 `run.log`，结构化结果见 `results.json`。
