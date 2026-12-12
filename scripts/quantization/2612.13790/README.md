# 复现：BiTonic（2612.13790）

- **arXiv ID**: 2612.13790
- **分析级别**: 精读（quantization → Qwen3-0.6B 复现）
- **复现日期**: 2026-12-11
- **目标模型**: Qwen/Qwen3-0.6B（HF hub 已缓存，CPU float32）

## 复现内容

在 NVFP4 配置下对比 KV cache 不量化 / 4-bit 量化两种设置，测量量化 KV 引入的注意力输出相对误差，验证论文关于 KV 量化误差的分析结论。

## 运行方式

```bash
cd scripts/quantization/2612.13790
/usr/bin/python3 demo.py            # 输出同时写入 run.log
```

环境：`/usr/bin/python3`（torch 2.8.0 + transformers 4.57.6，CPU）。
共享工具：上一级目录 `_common.py`（模型加载、校准/评估语料、RTN 量化、困惑度评估）。

## 说明与限制

- CPU 上采用"假量化"：权重/激活数值真实约束到量化网格后参与计算，数值结果与 GPU packed-int kernel 等价；存储节省按解析方式说明，不做真实打包。
- 评估语料为内置小样本（8 句 EVAL + 18 句 CALIB），用于相对比较而非绝对精度报告。
- 实测发现：通道平滑在本机 Qwen3-0.6B 的 KV 上未降低重建误差（2K: 0.839→1.386；8K: 0.751→1.432），论文数值收益主张未获支持；系统级 2.6× 加速依赖 Hopper FP8 Tensor Core，无法在 CPU 复现。复现聚焦论文核心机制的方向性验证，不等价于论文完整实验规模（位宽、模型数、迭代数均按 CPU 预算缩放，已在本文件与 demo 注释中标明）。
- 实际运行结果见 `run.log`；本 README 由流水线生成后按各 demo 实际输出核对。
