# GGUFlash（arXiv 2612.48743）复现

## 复现内容

1. **row-invariant 归约**：验证 1 行与验证 k 行时浮点归约顺序不变，逐行输出 bitwise 一致（投机解码无损的前提）；
2. **tape-and-fold 回滚**：草稿被拒绝时循环状态精确恢复到草稿前 tape（bitwise）。

## 运行

```bash
cd scripts/quantization/2612.48743
/usr/bin/python3 demo.py
```

## 与论文的差异

论文为 H100 上的 CUDA 引擎（5,040 对 greedy 输出 100% token 一致，2.96–6.21× llama.cpp）。本复现为 CPU 小张量数值模拟，验证一致性的两个机制，不涉及 kernel 吞吐。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
[row-invariant 归约] 朴素实现 fp32 中间结果 1 行 vs 8 行 bitwise 不同元素: 51/64（归约顺序敏感性）
                     bf16 输出不同元素: 0/64   row-invariant bitwise 一致: True
                     row-invariant 1 行 vs 8 行 bitwise 一致: True
                     一致位级输出 -> 投机验证可无损（论文 5,040/5,040 token 一致）
[tape-and-fold 回滚] 拒绝后状态与 tape bitwise 一致: True
```
