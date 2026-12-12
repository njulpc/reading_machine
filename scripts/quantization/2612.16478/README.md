# 复现：OPQSpec: Outlier-Preserved Quantization for Speculative Decoding

- **arXiv ID**: 2612.16478
- **分析级别**: 精读（quantization → Qwen3-0.6B 复现）
- **复现日期**: 2026-12-11
- **目标模型**: Qwen/Qwen3-0.6B（HF hub 已缓存，CPU float32）

## 复现内容

以模型自身模拟 draft-target 对，用激活加权 MSE(0.6)+特征 KL(0.1)+余弦(0.3)三合一评分做敏感性排序，对比均匀 4-bit 与"敏感层 8-bit（按三合一评分取前 1/8）/ 其余 4-bit"混合分配（平均 4.5 bit）的平均接受率（next-token 一致率代理）。

## 运行方式

```bash
cd scripts/quantization/2612.16478
/usr/bin/python3 demo.py            # 输出同时写入 run.log
```

环境：`/usr/bin/python3`（torch 2.8.0 + transformers 4.57.6，CPU）。
共享工具：上一级目录 `_common.py`（模型加载、校准/评估语料、RTN 量化、困惑度评估）。

## 说明与限制

- CPU 上采用"假量化"：权重/激活数值真实约束到量化网格后参与计算，数值结果与 GPU packed-int kernel 等价；存储节省按解析方式说明，不做真实打包。
- 评估语料为内置小样本（8 句 EVAL + 18 句 CALIB），用于相对比较而非绝对精度报告。
- 复现聚焦论文核心机制的方向性验证，不等价于论文完整实验规模（位宽、模型数、迭代数均按 CPU 预算缩放，已在本文件与 demo 注释中标明）。
- 实际运行结果见 `run.log`；本 README 由流水线生成后按各 demo 实际输出核对。
