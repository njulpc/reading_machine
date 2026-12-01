# 2611.39103 量化复现 —— ReCoNav

- **arXiv**：https://arxiv.org/abs/2611.39103
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. 低比特主干：`quant_rtn_group` W4 RTN
2. activation-weighted SVD 补偿：`activation_weighted_compensation` 把量化残差投影到激活协方差主方向并回加（论文的低秩补偿核心）
3. 不确定性触发：`uncertainty_trigger` 以 softmax 熵阈值决定补偿路径（高熵=不确定→触发）

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.39103/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.39103/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.39103 synthetic ===
w4_rtn_err=0.73759, w4+lowrank_comp_err=0.68623
mean_entropy_smooth=3.8369, mean_entropy_outlier=1.0660
trigger_rate_smooth=1.000, trigger_rate_outlier=0.406

=== 2611.39103 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式对首个 2D 权重执行 W4 + 低秩补偿并报告误差对比。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
