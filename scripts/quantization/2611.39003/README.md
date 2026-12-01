# 2611.39003 量化复现 —— PTQ-NAS-Bench

- **arXiv**：https://arxiv.org/abs/2611.39003
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. 可搜索 PTQ 配置网格：位宽 {2,4,8} × group {32,64} × 对称性（对应论文 PTQ 配置空间）
2. QNP 式敏感度：每层最佳/最差 KL 差距作为量化噪声敏感度，决定配置分配优先级
3. BitOps 预算约束：`search_layers` 按敏感度排序贪心分配，预算耗尽回退最低 BitOps 配置并如实记录

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.39003/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.39003/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.39003 synthetic ===
layer0: W2 g32 sym=True kl=0.205703 bitops=65536
layer1: W8 g32 sym=True kl=0.000070 bitops=262144
layer2: W8 g32 sym=True kl=0.000071 bitops=262144
layer3: W2 g32 sym=False kl=1.255643 bitops=65536
bitops_budget=629145, used=655360

=== 2611.39003 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式取模型前两个 2D 参数矩阵与合成激活执行完整搜索流程。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
