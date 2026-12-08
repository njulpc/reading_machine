# Column-Paired CSE（arXiv:2612.10603）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**部分一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.10603v1)，重点核对 §3 算法1/2、式1–3；全文可获取。分类分析文件：`papers/2026-12/quantization/2612.10603/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

原“INT4+字典”不是论文算法，现改为atan2/radius变换、圆周角度和半径Lloyd聚类、L1量化误差排序贪心无重叠列配对。移除错误15级NF4对照、没有计算尺度的MAC收益与虚构压缩比。

### 实际实现与配置

合成64×12矩阵枚举全部列对，角度8簇/半径4簇、15轮；Qwen使用相邻列候选和8轮聚类以控制二次搜索成本，固定候选明确为工程替代。码本数据依赖，无激活校准、无整数对称group量化、无混合精度。

### 未完成项与证据边界

Qwen没有全列对搜索；Lloyd不是全局最优聚类，未实现论文压缩存储容器、共享子表达式执行内核或分类/图像任务指标。全模型结果仅反量化重构，不能报告论文77–87%压缩率。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear、440,401,920权重，14 token；CE 4.913778 → 7.531778；生成4 token `[4695, 1128, 374, 264]`。权重/logits/loss有限值检查通过，196层浮点替换张量导出回读精确相等。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **77.91 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 OMP_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.10603/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.10603`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
{'pairs': [(3, 4), (0, 8), (1, 10), (2, 7), (5, 6), (9, 11)], 'mse': 0.0591726116836071, 'finite': True}
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。
