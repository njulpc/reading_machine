# BitECG（arXiv:2612.06337）数值诊断

本目录实现论文量化算子的数值路径和一个迷你合成训练实验，**不是完整 ECG 生物识别复现**。Qwen 实验是把算子直接用于预训练权重的 PTQ 诊断，不能替代论文 QAT。

## 代码审查与验证

审查日期：2026-12-08。算法一致性：**部分一致（修复前核心公式不一致）**。

依据：[原论文 PDF，III-A/B/C](https://arxiv.org/pdf/2612.06337)，已读取正文；HTML 获取失败，使用 PDF 文本。对应分析文件是 `papers/2026-11/quantization/2612.06337/tech_analysis.md`，分析文件的 absmean 概述不符合原文公式，以原文为准。

### 对照、修复及边界

- 权重按输出通道 L2 归一化，再减通道均值；β 为中心化后绝对均值，阈值为 0.7β，三值码为 −1/0/+1。反量化尺度按原文式 (2) **逐字实现 norm(W)·β/128**。原先直接 absmean/round 的算子已替换；不擅自删去 /128 来改善精度。
- 补齐式 (3) 的对称 A8 动态逐 token/卷积位置 absmax 量化（−127…127），STE 保留 latent 权重梯度；零通道有限值处理。无 group size、异常值分拆或数据驱动位宽搜索。
- 每个三值卷积前有 SubLN。首层与分类头保留 FP32；本 demo 的通道宽度、分类头仍为迷你版本，没有论文的 ArcFace/BN 嵌入头、KD、SupCon、人口统计再校准、评分白化或记录隔离数据协议。
- warmup 改为 30 epoch、AdamW 1e-3/cosine；QAT 为 3 epoch、1e-5。冻结 patch/head、更新 latent 主干与归一化是本 demo 对训练文字的工程解释，并非作者训练代码确认的细节。
- 修复原测试集只含最后一类的问题：合成数据按类随机分层，训练每类 51 条、测试每类 13 条，无样本交集。此切分仅适用于独立合成样本，不等同真实 ECG 的记录/会话隔离。
- 移除不属于本文的 group128 分支、未经验证的 16× 显存结论及“QAT 达到 FP32”结论。Qwen 保留 embedding/lm_head，避免量化共享输出权重连带更改输入嵌入；实际仍为浮点反量化执行，没有 packed 三值内核。

### 真实执行

**真实 Qwen3-0.6B：已跑通数值量化全路径；完整论文方法与精度：未复现。未使用 mock。**

在仓库根目录执行：

```bash
HF_HUB_OFFLINE=1 PYTHONPYCACHEPREFIX=/private/tmp/pycache08 /usr/bin/python3 -u scripts/quantization/2612.06337/demo.py --export-dir /private/tmp/quant_audit08/2612.06337
PYTHONPYCACHEPREFIX=/private/tmp/pycache08 /usr/bin/python3 -m py_compile scripts/quantization/2612.06337/demo.py scripts/quantization/2612.06673/demo.py scripts/quantization/test_review.py
PYTHONPYCACHEPREFIX=/private/tmp/pycache08 /usr/bin/python3 scripts/quantization/test_review.py
```

参数：默认运行 A+B；`--part a/b/all` 选择路径；`--export-dir` 可选；`QWEN_MODEL_PATH` 可指定本地模型。复用 HF 缓存 revision：
`c1899de289a04d12100db370d81485cdf75e47ca`。

环境：Apple M4 / 16 GiB，macOS 26.6.2，CPU 4 线程，MPS 不可用；Python 3.9.6、torch 2.8.0、transformers 4.57.6、safetensors 0.7.0、NumPy 2.0.2。

| 验证项 | 本次结果 |
|---|---|
| demo 子进程 | 退出 0；完整 A+B+导出 7.21 秒 |
| 合成分类 | FP32 100%；QAT **25%**，未达到 FP32 |
| 模型/tokenizer、输入准备 | 真实缓存加载；探针 55 token；无离线校准集，权重统计及 A8 尺度均直接计算 |
| 权重替换 | 196 个主干 Linear，440,401,920 权重；每层输入 A8 |
| 前向 | logits/loss 有限；CE 3.544649 → **108.568275** |
| 生成 | 4 token：`[16878,16878,16878,16878]`；明显退化 |
| 导出回读 | 196 个 FP32 替换张量逐个保存并精确比较通过 |
| 语法/导入/核心算子 | 编译通过；共享 6 项测试全通过 |

导出是依赖原始 checkpoint 的诊断替换张量，不是独立模型或低位打包格式；恢复时还需安装 `activation_int8` 输入 hook。未修改的参数从原始模型获取。清单说明该限制。实测记录在 `validation.json`；大文件仅在 `/private/tmp`。

未完成原因：实现只覆盖算子与迷你训练，缺少完整训练/评测组件和真实 ECG 数据；本次既未重现论文准确率，也不能从算子执行成功推断模型可用。保留了 LibreSSL 和非采样生成参数警告，均未导致退出失败。
