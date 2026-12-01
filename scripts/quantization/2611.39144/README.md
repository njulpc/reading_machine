# 2611.39144 量化复现 —— ZenMargin: Margin-Refined Two-Limb FP4 Attention for Long-Context Language Models

- **arXiv**：https://arxiv.org/abs/2611.39144
- **复现 demo**：`demo.py`（纯 NumPy 实现论文核心算法，默认 synthetic 小张量模式）

## 论文算法 ↔ 实现映射

1. causal centering：`causal_center` 减去因果累计均值（不偷看未来 token）
2. 轻量 Hadamard：`apply_hadamard` 平滑异常方向
3. two-limb FP4：`fp4_two_limb` = primary FP4 + residual FP4
4. online margin gate：score 近峰块才叠加 residual limb；用 top-1 检索命中率验证 margin 保持（论文核心指标）

## 运行环境

- 托管 Python（含 numpy），**无 torch / transformers**
- 命令：`python scripts/quantization/2611.39144/demo.py --mode synthetic`
- Qwen 模式：`python scripts/quantization/2611.39144/demo.py --mode qwen`

## 实际运行结果（本机真实执行输出）

```text
=== 2611.39144 synthetic ===
top1_match_uniform_fp4=0.719, top1_match_two_limb_gated=0.875
residual_limb_blocks=0.125 (primary 覆盖其余块)
memory_ratio_vs_bf16=0.281

=== 2611.39144 qwen ===
QWEN_BLOCKED: 依赖不可用：import torch 失败（ModuleNotFoundError: No module named 'torch'）。托管 Python 未安装 PyTorch，真实 Qwen 前向被阻塞。
```

## Qwen3-0.6B 适配说明

qwen 模式对真实 k_proj 权重验证 primary/two-limb FP4 重建误差。Qwen3-0.6B 上下文较短，长上下文检索场景以合成 Q/K 模拟。

## 阻塞与限制（如实记录）

- `--mode qwen` 被阻塞：托管 Python 缺少 `torch`（`ModuleNotFoundError: No module named 'torch'`），
  无法下载/加载 Qwen/Qwen3-0.6B 权重执行真实前向。代码中 `try_load_qwen` 真实尝试导入与加载，
  失败原因原样打印，未伪造任何模型输出。
- synthetic 结果为小张量算法验证（分布假设见 `qwen3_common.make_*`），不能替代论文在真实 LLM 上的精度数字。
- 论文的硬件/系统级收益（kernel、流量、延迟）仅以软件代理指标近似，未复现专用 kernel。
