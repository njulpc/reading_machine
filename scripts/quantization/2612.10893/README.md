# TurboQuant / Vehicular Estimator（arXiv:2612.10893）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**部分一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.10893v1)，重点核对 §5.2、§6.2；全文可获取。分类分析文件：`papers/2026-12/quantization/2612.10893/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

原球面2维PQ丢弃各子向量幅度，导致高位宽失真不降，并非论文算法。改为层名稳定哈希生成QR正交旋转、方向乘sqrt(d)、标准高斯标量Lloyd–Max、反旋转乘原FP32幅度；不再强行归一化重构向量。

### 实际实现与配置

合成128×64方向验证2/3/4bit；标准高斯码本在[-8,8]确定性16001点积分、最多150轮，是数值近似。Qwen对完整输入维按层生成QR，4bit逐坐标，逐输出方向幅度FP32、激活FP32，无数据校准。

### 未完成项与证据边界

没有 REACH/LRP结构化剪枝、重新训练、DPA-RDCNN或802.11p链路/BER评测。有限样本比值不是对理论期望上界的证明；Qwen保持lm_head/embedding，但并未实现信道模型的skip/head特殊处理。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear、440,401,920权重，14 token；CE 4.913778 → 5.717750；生成4 token `[7281, 11, 10339, 279]`。权重/logits/loss有限值检查通过，196层浮点替换张量导出回读精确相等。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **38.97 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 OMP_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.10893/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.10893`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
{'bits': 2, 'mse_per_coord': 0.001785089261829853, 'ratio_to_asymptotic_reference': 1.8279314041137695}
{'bits': 3, 'mse_per_coord': 0.0005176690174266696, 'ratio_to_asymptotic_reference': 2.1203722953796387}
{'bits': 4, 'mse_per_coord': 0.00014288815145846456, 'ratio_to_asymptotic_reference': 2.3410794734954834}
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。
