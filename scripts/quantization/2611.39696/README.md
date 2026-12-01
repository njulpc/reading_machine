# 2611.39696 量化复现 —— DIAPASON

- **arXiv**：https://arxiv.org/abs/2611.39696
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. 自蒸馏：teacher = 自身 FP 权重输出，student = 对称 int4 group 量化权重，MSE 蒸馏损失
2. STE：rounding 直传梯度；采用 LSQ 式可学习 per-group scale 参数化（范围内梯度 round(w/s)-w/s，越界返回饱和值）
3. 实现差异说明：论文为全权重量化感知微调，本 demo 在小张量上用 scale 参数化以保证收敛稳定，两者蒸馏目标一致

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.39696/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.39696/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.39696 synthetic ===
w4_ptq_out_err=0.10379, w4_qat_self_distill_out_err=0.08982
distill_loss first=0.030607, last=0.022920

=== 2611.39696 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式对首个 2D 权重执行 200 次迭代的自蒸馏并报告蒸馏损失收敛与输出误差。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
