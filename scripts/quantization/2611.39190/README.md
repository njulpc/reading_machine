# 2611.39190 量化复现 —— CMPQ

- **arXiv**：https://arxiv.org/abs/2611.39190
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. 标准 GPTQ：`gptq_lite` 实现 OBS 补偿量化（Hessian=X^TX、对角阻尼）
2. CMPQ divergence 感知阻尼：`batch_divergences` 计算校准批次间输入分布 KL，`gptq_div_damped` 按维度 divergence 加权阻尼
3. 对照实验：分布漂移校准批次 + 分布外测试批次上比较两种阻尼的输出误差

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.39190/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.39190/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.39190 synthetic ===
ood_output_err_gptq_std=0.84708, gptq_div_damped=0.09271

=== 2611.39190 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式对首个 2D 权重（转置为 GPTQ 布局）执行标准 GPTQ-lite 量化误差验证。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
