# Dhīr（arXiv:2612.09052）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**不一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.09052v1)，重点核对 §2.6；全文可获取。分类分析文件：`papers/2026-12/quantization/2612.09052/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

纠正 FP32 被标为 BF16、PPL 的预测 token 数应为长度减1、单边区间/常量组的仿射量化、共享 lm_head/embedding 被连带改写、尺寸漏计未量化参数。撤回 Q4_K_M 等价、真实文件压缩及与论文七基准等价的说法。

### 实际实现与配置

Qwen3-0.6B 的196个主干Linear，W4/W8、输入维group128非对称RTN，FP32激活/embedding/lm_head；40句固定文本及40道手写QA，无校准/重要性矩阵。报告假设 bit-pack 权重+每组FP32 scale/uint8 zero+未量化参数的字节估算。

### 未完成项与证据边界

论文为 Dhīr 模型、GGUF 混合4/6-bit及多语言 importance matrix；本目录只是普通RTN对照，没有该模型、量化器、训练或七项任务评测。不能用本结果确认论文量化保真结论。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear完成W4/W8替换及前向/短生成评测，最后W8状态196层浮点替换张量导出精确回读。详细数值见下方本次输出摘录。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **55.70 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 OMP_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.09052/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.09052`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
[FP32] PPL=9.47 QA=31/40 est_size=2.384 GB (17s)
[W4] PPL=11.60 QA=27/40 est_size=0.860 GB (17s)
[W8] PPL=9.35 QA=33/40 est_size=1.080 GB (17s)
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。
