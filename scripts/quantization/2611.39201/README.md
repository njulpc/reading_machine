# 2611.39201 量化复现 —— NestMSQ

- **arXiv**：https://arxiv.org/abs/2611.39201
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. 嵌套 scale：INT8 group scale 一次校准，INT4 = INT8 grid 上每 16 个刻度取 1 个（`_nested_dequant`）
2. 多模式推理：`mode_err` 评估 W4A4 / W8A8 / W4A16 / W8A16 四种模式的输出误差，共享同一套校准 scale

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.39201/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.39201/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.39201 synthetic ===
mode W4A4: out_rel_err=0.70781
mode W8A8: out_rel_err=0.62167
mode W4A16: out_rel_err=0.63094
mode W8A16: out_rel_err=0.62124
nested scales 一次校准，四种模式共享。

=== 2611.39201 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式对首个 2D 权重报告 W4A4 与 W8A16 两模式误差。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
