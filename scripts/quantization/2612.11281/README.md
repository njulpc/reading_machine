# BiLSTM compression（arXiv:2612.11281）审查后的数值诊断

## 代码审查与验证

审查日期：2026-12-09。算法一致性结论：**部分一致**。这不是完整论文复现。

依据：[原论文 v1 HTML](https://arxiv.org/html/2612.11281v1)，重点核对 §III-C/G/H；全文可获取。分类分析文件：`papers/2026-12/quantization/2612.11281/tech_analysis.md`。原分析若与原文冲突，以原文为准。

### 差异与修复

修复PAD与正向词ID冲突，保留独立PAD/UNK；词表裁剪将稀有词映射UNK而非删除。修复双向终态读取：拼接正反向final hidden，不能取最后时间点的反向输出。将fake INT8替换为真实qnnpack动态qint8 LSTM/Linear，并使用实际序列化字节测量。

### 实际实现与配置

合成6000训练/800测试，5epoch，2000词、64维embedding、单层BiLSTM hidden16；90/97%一次幅度剪枝（非lottery-ticket）。Embedding保留FP32。另运行真实Qwen逐输出通道W8/FP32激活辅助诊断，非BiLSTM模型迁移。

### 未完成项与证据边界

没有论文2M Amazon数据、两层hidden64网络、迭代彩票剪枝、KD和ONNX部署。ONNX状态通过实际依赖检查输出，不沿用旧“安装失败”说法；Qwen路径为额外数值对照，不能验证论文任务精度或ONNX 3.6×速度。

### 本次执行记录

**真实 Qwen3-0.6B：已跑通本目录的数值量化路径。完整论文方法：未跑通。未使用 mock。**

真实Qwen：196个主干Linear、440,401,920权重，14 token；CE 4.913778 → 5.088216；生成4 token `[3555, 525, 279, 7567]`。权重/logits/loss有限值检查通过，196层浮点替换张量导出回读精确相等。 进程退出码 **0**，包括合成/任务测试与导出的总耗时 **6.53 秒**。存在并行CPU评测，耗时仅作运行记录，不作为性能基准。

环境：Apple M4 / 16 GiB，macOS 26.6.2，Python 3.9.6，torch 2.8.0、transformers 4.57.6、datasets 4.5.0、NumPy 2.0.2、safetensors 0.7.0。主动使用CPU、4线程；本次检测MPS可用，但没有使用。真实模型与tokenizer来自HF缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`。

在 `/Volumes/mac_data/workspace/kimi_论文/reading_machine` 实际执行：

```bash
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache09 OMP_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 QUANT_EXPORT_ROOT=/private/tmp/quant_review09 /usr/bin/python3 -u scripts/quantization/2612.11281/demo.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache09 /usr/bin/python3 -m compileall -q scripts/quantization/2612.* scripts/quantization/review_common.py scripts/quantization/test_review.py
```

语法/导入检查通过；10项公式与回归测试全部通过，覆盖单边量化、W2²、STE、bias码、尾部打包、选项、列配对、QR/Lloyd、CoSR和双向LSTM。若demo提供 `--mode toy/qwen/all`，默认all分别执行小模型与真实Qwen路径；09052/10185直接执行完整任务评测。

导出在 `/private/tmp/quant_review09/2612.11281`：逐层FP32替换张量和清单，恢复需要原始checkpoint、同名层替换及本目录的激活hook（若有）。这不是独立模型、packed低位部署或压缩文件大小证明。embedding/lm_head保持原始FP32；未提交模型/缓存。`run.log` 已更新为本次真实命令与输出，原来的过强结论不再沿用。

本次输出摘录：

```text
[baseline] acc=99.12 disk=545 KB
[prune97%] acc=78.50 (Δ=-20.62) disk=545 KB (稠密存储不变)
[prune90%] acc=94.25 (Δ=-4.88)
[vocab↓] 词表 2002->50 (9.5×) acc=99.62 (Δ=+0.50)  论文: 3.4× 仅 −0.14 点
[int8] acc=99.12 (Δ=+0.00) fp32=1.1ms dynamic-int8=1.5ms (真实 qint8 LSTM/Linear，FP32 embedding; ONNX full pipeline not implemented; installed=[False, False])
[non-additive] 联合Δ=-21.12 点, 单独之和=-20.12 点 (论文: 0.79 vs 0.41, 不可加)
[simple vocab+int8] acc=99.62 size=31 KB (论文: 4.7× 更小且近乎无损)
```

LibreSSL/非采样生成参数警告不影响退出码；BiLSTM还有torch.ao弃用和qnnpack reduce_range警告。不能把成功退出、有限值或单次小数据结果解释为论文精度、可靠性或速度复现。
