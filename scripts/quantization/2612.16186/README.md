# 复现：ASIQ: Adaptive-Scale Integer Quantization and FeFET-RRAM Computing-in-Memory Co-Design

- **arXiv ID**: 2612.16186
- **分析级别**: 精读（quantization → Qwen3-0.6B 复现）
- **复现日期**: 2026-12-11
- **目标模型**: Qwen/Qwen3-0.6B（HF hub 已缓存，CPU float32）

## 复现内容

实现 ASIQ 核心算法：低比特整数尾数 + 移位兼容离散 scale（每权重贪心选档最小化重建误差），对照同预算阵列级均匀 INT（M2S2 vs INT4、M3S2 vs INT5），报告线性层 L2 相对误差与全模型困惑度。

## 运行方式

```bash
cd scripts/quantization/2612.16186
/usr/bin/python3 demo.py            # 输出同时写入 run.log
```

环境：`/usr/bin/python3`（torch 2.8.0 + transformers 4.57.6，CPU）。
共享工具：上一级目录 `_common.py`（模型加载、校准/评估语料、RTN 量化、困惑度评估）。

## 说明与限制

- CPU 上采用"假量化"：权重/激活数值真实约束到量化网格后参与计算，数值结果与 GPU packed-int kernel 等价；存储节省按解析方式说明，不做真实打包。
- 评估语料为内置小样本（8 句 EVAL + 18 句 CALIB），用于相对比较而非绝对精度报告。
- 复现聚焦论文核心机制的方向性验证，不等价于论文完整实验规模（位宽、模型数、迭代数均按 CPU 预算缩放，已在本文件与 demo 注释中标明）。
- 实际运行结果见 `run.log`；本 README 由流水线生成后按各 demo 实际输出核对。
