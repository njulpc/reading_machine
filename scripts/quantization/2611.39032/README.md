# 2611.39032 量化复现 —— Reducing Memory Traffic in FP4 LLM Training

- **arXiv**：https://arxiv.org/abs/2611.39032
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. producer-local FP4：前向用 FP32 主权重，反向所需激活在 producer 处 `fp4_quant_dequant` 存储、consumer 处 dequant
2. FP32 寄存器式累加：梯度以 float64 累加器累积（NumPy 中模拟寄存器高精度累加）
3. two-microbatch 窗口：batch 拆为 2 个 microbatch，FP4 shadow 仅存活于窗口内
4. 流量代理：traffic_ratio_fp4_vs_fp32 = 4/32 = 0.125

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.39032/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.39032/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.39032 synthetic ===
grad1_rel_err=0.02711, grad2_rel_err=0.07405
w1_update_rel_err=0.000016, w2_update_rel_err=0.000043
traffic_ratio_fp4_vs_fp32=0.125

=== 2611.39032 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式对首个 2D 权重执行 FP4 量化误差验证（仅连通性测试；论文针对训练流量，真实训练需 PyTorch 训练栈）。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
