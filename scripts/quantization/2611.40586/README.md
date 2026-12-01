# 2611.40586 量化复现 —— SelfQuant

- **arXiv**：https://arxiv.org/abs/2611.40586
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. KL 敏感度代理：`layer_kl` 计算每层量化前后输出的 softmax KL 散度
2. 固定 byte 预算贪心分配：`greedy_alloc` 从全 2bit 起步，按 KL-per-byte 收益升级位宽直至预算耗尽
3. uniform 基线：预算内最高统一位宽，对照验证混合精度收益

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.40586/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.40586/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.40586 synthetic ===
budget=11059B, greedy_alloc=[8, 8, 4, 4, 8, 4], used=10368B
uniform_alloc=[4, 4, 4, 4, 4, 4], kl_greedy=0.981566, kl_uniform=0.996250

=== 2611.40586 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式取前三个 2D 参数矩阵执行预算分配。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
