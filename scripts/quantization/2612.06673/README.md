# 编辑与量化顺序数值诊断（arXiv:2612.06673）

这是 **Qwen3-0.6B + 合成情感 rank-1 编辑 + 普通 RTN** 的数值对照，不是论文的 abliteration/GGUF 实验，也不验证拒绝率或安全行为结论。

## 代码审查与验证

审查日期：2026-12-08。算法一致性：**部分一致（仅 A/C 顺序代数；完整实验不一致）**。

已阅读[原论文 HTML，§3.2–3.4、附录 B](https://arxiv.org/html/2612.06673v1)及 `papers/2026-12/quantization/2612.06673/tech_analysis.md`。论文以 GGUF/importance matrix、真实编辑和行为评测为依据；普通 per-channel RTN 不能冒充 GGUF。

### 修复与可核查差异

- 原先常规 8/4/2-bit 对照只量化单层，却用全模型量化解释结果；现在每个条件独立从原始权重重建，量化 196 个主干 Linear。embedding/lm_head 保留 FP32，激活 FP32。
- 对称逐输出通道 absmax RTN，范围 ±(2^(b−1)−1)，无分组、importance 校准、异常值分流或自动混合精度。“2-bit”实际只有三个对称码点，**不是 Q2_K**。
- 修复 forced Route A 漏加 ΔW：现在是 Q(W+ΔW)，C 为 Q(W) 加独立 FP32 rank-1 forward adapter。逐条件检验 adapter 与浮点合并计算的误差 <0.002。
- forced 条件仅指定编辑层 2-bit、其余主干 4-bit，是工程对照，不等同论文强制 q2_K 张量布局。
- 修正量化噪声混淆：输出匹配量化基座下的编辑效应 A−Q(base)、C−Q(base)，另报差分中的差分。原日志的“保留率”不作为行为证据。
- 合成编辑由 4 个情感提示、27 token 的第 20 层输入 SVD 方向和残差方向构成，强度 6；没有拒绝方向搜索。断言 good/bad 均是单 token，避免误测词片段。
- 原 README 的“8/4-bit 支持论文结论”“forced 编辑保留 84%”已撤回：旧 forced A 没有编辑，而且 logit 差与论文拒绝百分比不具可比性。

未实现：MPOA/ARA、Route B、GGUF Q8_0/K-quant、各变体自己的 importance matrix（论文 Qwen 校准 129×512 token）、论文大型模型、WildGuard/能力评测及重复运行噪声带。因此完整论文仍未复现；不能把差异归因于某个已证实机制。

### 真实执行

**真实 Qwen3-0.6B：已跑通数值量化全路径；完整论文：未跑通。未使用 mock。**

仓库根目录命令：

```bash
HF_HUB_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache08 /usr/bin/python3 -u scripts/quantization/2612.06673/demo.py --export-dir /private/tmp/quant_audit08/2612.06673
PYTHONPYCACHEPREFIX=/private/tmp/pycache08 /usr/bin/python3 -m py_compile scripts/quantization/2612.06337/demo.py scripts/quantization/2612.06673/demo.py scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache08 /usr/bin/python3 scripts/quantization/test_review.py
```

`--export-dir` 可选；`QWEN_MODEL_PATH` 可替换模型路径。使用本机真实 HF 缓存 revision `c1899de289a04d12100db370d81485cdf75e47ca`，无下载或 mock 回退。Apple M4 / 16 GiB、macOS 26.6.2、CPU 4 线程，MPS 不可用；Python 3.9.6、torch 2.8.0、transformers 4.57.6、safetensors 0.7.0、NumPy 2.0.2。

本次 demo **退出 0，14.89 秒**。真实模型/tokenizer加载、4 条输入准备、激活统计/SVD、各条件 196 层权重替换、有限值前向、每条件生成 4 token、196 层导出精确回读和 adapter 回读比较均通过。FP 基座 gap=1.529656，FP 编辑 gap=0.752398。

| 条件 | A−量化基座 | C−量化基座 | adapter/合并最大误差 |
|---|---:|---:|---:|
| 8-bit | −0.808606 | −0.755321 | 0.00000736 |
| 4-bit | −0.085481 | +0.400561 | 0.00001429 |
| 2-bit（三值码） | −0.210003 | −0.065331 | 0.00000024 |
| forced 2/4-bit | −1.137540 | +0.008682 | 0.00000244 |

这些是情感 logit 诊断，4-bit 下编辑效应符号不同，不能概括为顺序无关。详细结果和生成 token 见 `validation.json`。语法/导入检查通过，6 项共享回归测试全通过。

最后一个条件导出为 FP32 基座替换张量 + `adapter.pt` + 清单，恢复需原始 checkpoint 和 `adapter_output` hook；不是独立 GGUF/压缩部署模型。大文件保存在 `/private/tmp`，不提交。LibreSSL 及非采样生成参数警告仍出现，未影响退出码。
