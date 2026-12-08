# BitAcc（arXiv:2612.09494）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**部分一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.09494v1)，重点核对 §2.2–2.3、§3.1；全文可获取。分类分析文件：`papers/2026-12/quantization/2612.09494/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

加入三值输入/保留码检查与结果断言；修正KV格式应为BF16并计入新token写入；删除“同量级即验证roofline”的说法。原注释8-bit但计算2字节互相矛盾；原声称算术强度小于1也无计算依据。

### 实际实现与配置

小张量用00/01/11两位码、INT8输入、INT32累加逐项对照。流量计算仅示例 MHA、2bit权重+BF16 KV。Qwen采用逐输出通道absmean三值权重及逐token A8；其余为FP32。

### 未完成项与证据边界

没有 BitNet预训练、bank/DIMM PE、LUT共享调度、RTL、Ramulator或面积/吞吐测量；Qwen是反量化浮点算子诊断，整模型不运行打包datapath。FP32非量化路径与论文BF16也不同。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear、440,401,920权重，14 token；CE 4.913778 → 13.756342；生成4 token `[56040, 56040, 56040, 56040]`。权重/logits/loss有限值检查通过，196层浮点替换张量导出回读精确相等。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **4.96 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 OMP_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.09494/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.09494`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
[ternary datapath] 功能正确: True  压缩(FP32→2-bit): 16.0×
[BitNet 125M@32tok] 权重 0.031 GB + KV 0.002 GB = 0.033 GB/token
[BitNet 125M@2048tok] 权重 0.031 GB + KV 0.101 GB = 0.132 GB/token
[BitNet 1.3B@32tok] 权重 0.325 GB + KV 0.006 GB = 0.331 GB/token
[BitNet 1.3B@2048tok] 权重 0.325 GB + KV 0.403 GB = 0.728 GB/token
[BitNet 7B@32tok] 权重 1.750 GB + KV 0.017 GB = 1.767 GB/token
[BitNet 7B@2048tok] 权重 1.750 GB + KV 1.074 GB = 2.824 GB/token
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。
