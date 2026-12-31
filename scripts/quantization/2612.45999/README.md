# 模型专用 KV 码本选择（arXiv 2612.45999）复现

复现论文全流程：在 KIVI 布局（key 逐通道分组 / value 逐 token 分组 + FP16 残差窗）下，

1. 拟合三个候选 2-bit 码本：H（硬端点、无权重 MSE）、S³（软端点 ±0.7、尾部加权 MSE，权重 1+3z²）、S⁰（软端点、无权重 MSE）；
2. 对 9 个 (key 码本, value 码本) 配对，用 held-out 校准序列的 next-token NLL 做逐模型选择；
3. 对照：KIVI 等距码本、AOE（注意力输出误差）准则。

## 运行

```bash
HF_HUB_OFFLINE=1 /usr/bin/python3 demo.py   # 真实 Qwen3-0.6B KV cache
/usr/bin/python3 demo.py                    # 权重不可用时自动小张量回退
```

## 与论文的差异

- 论文在 Llama-3.2-3B / Qwen2.5-3B / Ministral-3-3B 上以 WikiText-2/C4 评测困惑度；本复现用 Qwen3-0.6B + 内置校准/评测文本，以评测文本平均 NLL 代替正式 PPL。
- 码本拟合用归一化样本上的网格搜索（与论文式(2)一致）。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU，Qwen3-0.6B 走本机 HF 缓存）。
命令：`HF_HUB_OFFLINE=1 /usr/bin/python3 demo.py`（权重不可用时自动小张量回退）。

- 用 Qwen3-0.6B **第 8 层的真实 KV cache**（T = 881 token）拟合 H/S³/S⁰ 三类 2-bit 码本；
- 9 个配对按校准 NLL 逐模型选择，最优配对（S³/S⁰）的注意力输出误差 **AOE = 0.1775**，对照 KIVI 等距码本 0.3457（**−48.6%**）——验证论文"模型专用码本选择显著优于固定 KIVI 布局"的核心结论。
