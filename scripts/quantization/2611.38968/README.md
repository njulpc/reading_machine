# 2611.38968 量化复现 —— Joint KV-Cache and Recurrent-State Quantization in Hybrid Linear-Attention LLMs

- **arXiv**：https://arxiv.org/abs/2611.38968
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. 联合位宽预算分配：`allocate_budget` 在 KV bits + state bits ≤ 预算的网格上按代理误差最小选点（对应论文弱耦合假设下分别标定误差曲线再联合选点）
2. 误差反馈：`quantize_state_with_error_feedback` 对 state 递推序列做带反馈缓冲的量化，抑制舍入漂移（论文 error feedback 核心）
3. 内存占比：memory_ratio_vs_bf16 按 bits 线性近似

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.38968/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.38968/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.38968 synthetic ===
budget=10bits -> kv_bits=4, state_bits=6, proxy_err=0.22992
4bit state, 200 steps: err_with_error_feedback=0.11039, err_without=1.81707
memory_ratio_vs_bf16=0.312

=== 2611.38968 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

Qwen3-0.6B 为稠密 full-attention 模型，无 recurrent state。qwen 模式对真实 k_proj/v_proj 权重执行论文的联合位宽分配逻辑（state 以 v_proj 张量代理），不声称复现 hybrid 模型的 state 语义。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
