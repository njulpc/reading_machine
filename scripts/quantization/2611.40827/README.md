# 2611.40827 量化复现 —— KLI-Quant

- **arXiv**：https://arxiv.org/abs/2611.40827
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. 敏感度加权目标：`channel_sensitivity` 以逐通道置零的输出影响幅度作为 KLI 敏感度，`weighted_quant` 对敏感通道放大后量化再缩回（缩放截断 [0.8,2.0]）
2. 低秩 bypass：对 top 敏感通道残差在激活协方差主方向上低秩回加
3. 两阶段残差校准：`two_stage_calibrate` 量化后重估残差 scale 并截断补偿

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.40827/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.40827/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.40827 synthetic ===
w4_rtn_err=0.61999
sens_weighted_err=0.63350, +lowrank_bypass(top4)=0.46478
two_stage_residual_calib_err=0.18640

=== 2611.40827 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式对首个 2D 权重执行加权量化与 bypass 误差对比。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
