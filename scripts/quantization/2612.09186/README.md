# Bit Flips in Edge AI（arXiv:2612.09186）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**部分一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.09186v1)，重点核对 §III-C、IV-C；全文可获取。分类分析文件：`papers/2026-12/quantization/2612.09186/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

修正每通道W8尺度、INT32 bias 使用输入尺度×权重尺度，使用float64计算并夹紧转换以防正界溢出；输入尺度从256个训练图像收集。修正按存储位数抽样而非各层等概率，非有限值输出记失败；修复校准hook误返回张量导致输入被替换的问题。

### 实际实现与配置

合成CNN：1500训练/400测试，10epoch；每种随机场景30次、位位置场景60次。W8对称逐输出通道；bias INT32，激活仍浮点（不是完整integer部署）。Qwen W8逐输出通道，14 token，并在第一层q_proj的首个INT8码翻转符号位后前向/生成。

### 未完成项与证据边界

没有 HiRISE、MobileNet/ResNet、TFLite、TensorRT、Hailo或辐射/跨平台重放；随机场景按权重和bias分别抽样，不等于论文联合所有对象的memory模式。小规模准确率不能替代论文严重故障率及置信区间。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear、440,401,920权重，14 token；CE 4.913778 → 5.088442；生成4 token `[3555, 525, 279, 7567]`。权重/logits/loss有限值检查通过，196层浮点替换张量导出回读精确相等。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **12.19 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 OMP_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.09186/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.09186`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
[clean] FP32 acc=100.00 | INT8 acc=100.00 | 权重字节 FP32=44096B vs INT8=11024B (4×)
[flip x8]   FP32 权重 81.25 (-18.75) | INT8 权重 100.00 (+0.00)
[剂量对照]  FP32 x32 65.31 vs INT8 x8 100.00（每比特内存等剂量）| INT8 压力 x32 100.00
[bias 随机] x1 85.29 | x4 46.78
[bitpos bias-32bit] {'sign': 46.92, 'high': 46.81, 'low': 100.0}
[bitpos int8-weight] {'sign': 100.0, 'high': 100.0, 'low': 100.0}
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。
