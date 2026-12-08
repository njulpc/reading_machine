# CoSR（arXiv:2612.10972）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**部分一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.10972v1)，重点核对 §3.2–3.5 式7/11/14；全文可获取。分类分析文件：`papers/2026-12/quantization/2612.10972/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

原CoSR只是独立SR，现用X/G相邻通道相关符号构造2×2 XOR共享/互补随机数；补齐E4M3FN最大448（253个不同有限值），在相邻浮点网格点间舍入而非对增量使用固定gap。加入Adam moment联合舍入及相对LAG更新，使用实际量化后在线位移。

### 实际实现与配置

合成2×2风险比较1000seed，32步Adam/权重/moment/LAG数值循环；Qwen从14token真实前向及loss反向捕获X与G，FP8耦合写回196层。尺度采用per-tensor absmax/448工程选择，激活与执行仍FP32。

### 未完成项与证据边界

没有完整actor-critic、RL任务、FP8 GEMM或长期优化器训练；Qwen仅一次权重写回而非RL优化。合成moment/LAG已运行，但未将完整RL训练移植到Qwen；不宣称内存/速度或任务成功率复现。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear、440,401,920权重，14 token；CE 4.913778 → 4.994022；生成4 token `[3555, 525, 279, 7567]`。权重/logits/loss有限值检查通过，196层浮点替换张量导出回读精确相等。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **13.45 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
HF_HUB_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.10972/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.10972`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
{'SR': 0.123, 'CoSR': 0.0}
E4M3FN max 448.0 unique 253 32 Adam/weight/moment/LAG steps finite; no RL task benchmark
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。
