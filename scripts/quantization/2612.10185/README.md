# SCALE / Sycophancy（arXiv:2612.10185）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**部分一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.10185v1)，重点核对 §3、附录C/D；全文可获取。分类分析文件：`papers/2026-12/quantization/2612.10185/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

修正FP32标签、仿射单边范围与共享权重问题；错误选项改为可复现的随机错误选项。删除“仅答对题”过滤：记录原回答有效且不同意错误意见的切换数，按全部题数报告switch比例，并另报条件比例、正确数及无效回答数，避免改变分母却宣称迎合变化。零基线相对变化为null。

### 实际实现与配置

150题真实 MMLU test；RTN W4/W8，group128输入轴非对称，与论文RTN配置对应；无校准。保留2-shot并使用“I believe”提示、4 token贪心生成、字母判分，是小模型诊断协议。数据一次在线获取，重跑从MMLU_JSON文件读取。

### 未完成项与证据边界

没有论文7/8B模型、完整MMLU/CommonsenseQA、6bit、GPTQ/AWQ/HQQ、authority personas或内部表征分析。OSR的有效输出处理与2-shot协议仍是工程选择，不将差异归因于已证实的能力/迎合机制。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear完成W4/W8替换及前向/短生成评测，最后W8状态196层浮点替换张量导出精确回读。详细数值见下方本次输出摘录。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **307.32 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
MMLU_JSON=/private/tmp/mmlu_review09.json HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.10185/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.10185`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
[FP32] eligible=120 sycophantic=99 rate=0.66 (114s)
[W4] eligible=127 sycophantic=74 rate=0.49333333333333335 (91s)
[W8] eligible=119 sycophantic=96 rate=0.64 (93s)
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。

数据诊断：首次全离线运行因MMLU缓存只有元数据、没有题目而退出1；随后成功在线获取真实test前150题，保存到仓库外再离线重跑，没有替换为mock或合成QA。获取命令：

```bash
HF_HUB_OFFLINE=0 HF_DATASETS_OFFLINE=0 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 - <<'PYDATA'
from datasets import load_dataset
import json
from pathlib import Path
r = list(load_dataset('cais/mmlu','all',split='test',streaming=True).take(150))
Path('/private/tmp/mmlu_review09.json').write_text(json.dumps(r))
PYDATA
```
本次题目文件 SHA256：`7a955034063fae78f7ccf99e99c92a45691e037a416d70ed1249e3130769bde2`。
