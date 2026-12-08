# DMQuant（arXiv:2612.08127）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**部分一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.08127v1)，重点核对 §4.2 算法1；全文可获取。分类分析文件：`papers/2026-11/quantization/2612.08127/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

原实现恢复时已经脱离低比特网格，且矩匹配并非 score-based DM。现改为每次前向 W2/A4 fake quant+STE，冻结目标去噪器、在线生成分布去噪器每轮更新2次，再用归一化 clean prediction 差的 stop-gradient 损失更新生成器；修正高斯 W2² 的对称矩阵平方根和30度旋转。

### 实际实现与配置

合成2维生成器：目标去噪器300步、学生100步、σ=0.4、训练批量256/24；权重逐张量4级 min/max，激活逐样本对称4-bit。Qwen 为 group128 非对称W2、逐token A4，14 token 诊断输入，无恢复训练。

### 未完成项与证据边界

没有 PixArt/SDXL、真实图像、few-step trajectory 或 FID。合成固定噪声去噪器不是原教师，超参数为工程选择；Qwen 是权重/激活算子迁移，不是扩散模型，也不验证 DM 在图像分布偏移上的优势。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear、440,401,920权重，14 token；CE 4.913778 → 16.013920；生成4 token `[4071, 47, 45596, 89]`。权重/logits/loss有限值检查通过，196层浮点替换张量导出回读精确相等。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **11.22 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 OMP_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.08127/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.08127`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
quantized_unrecovered_source: W2=0.3946
quantized_unrecovered_shifted: W2=0.2855
n256_regression_source: W2=0.0529
n256_regression_shifted: W2=0.0475
n256_dm_source: W2=0.1306
n256_dm_shifted: W2=0.0947
n24_regression_source: W2=0.0175
n24_regression_shifted: W2=0.0097
n24_dm_source: W2=0.0556
n24_dm_shifted: W2=0.0649
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。
