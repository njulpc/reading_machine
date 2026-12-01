# 2611.39003 — PTQ-NAS-Bench

## 代码审查与验证

审查日期：2026-12-02（Asia/Shanghai）。算法一致性：**不一致**。

依据：[原论文全文](https://arxiv.org/html/2611.39003v1)；对应分析文件在 `papers/2026-11/quantization/2611.39003/tech_analysis.md`。本次已阅读全文方法/公式；以下不足来自当前实现缺失或验证任务/硬件不匹配，不能解释为论文未公开。原 README 中“完整核心复现”及旧环境缺少torch的说明已由本次实测替换。

### 差异与修复

补充论文 QNP 公式函数 sum(meanTrace(H_l)*||Q(W_l)-W_l||²)，明确其需要损失 Hessian trace，不能拿输出 KL 当 QNP。修复搜索预算预留与不可行预算检测。

当前配置：synthetic W2/4/8、group32/64、对称/非对称，激活8bit仅BitOps记账；Qwen W4A32、group64 非对称。

仍未完成：未实现 NAS-Bench-201 的15625架构与324配置联合搜索、CIFAR评估或硬件映射。synthetic 为4层输出 KL 启发式；Qwen 为统一 W4 基线，不是论文 NAS 或 QNP 搜索。

### 功能验证

synthetic 退出码0，实际输出（流量/内存数字仅理论代理）：

```text
layer0: W2 g32 sym=False kl=0.165648 bitops=65536
layer1: W4 g32 sym=False kl=0.009104 bitops=131072
layer2: W8 g32 sym=False kl=0.000037 bitops=262144
layer3: W4 g32 sym=False kl=0.013520 bitops=131072
bitops_budget=629145, used=589824
```

真实 Qwen3-0.6B：已跑通本目录所述**数值诊断路径**；完整论文复现：**未跑通**。实际进程退出码 `0`，总耗时 `97.61s`。替换线性层 `196`，权重元素 `440401920`，cache.update 调用 `0`。相对参考 logits 误差 `0.49404421`；生成 token IDs：`[50, 3948, 220, 16, 22, 488, 220, 17, 20, 3019, 553, 3019, 13, 220, 16, 22, 488]`。

实际完成真实模型/tokenizer加载、两条提示的校准/统计、上述量化替换、量化后前向与4 token贪心生成。权重路径逐层导出并精确回读 dequantized FP32 NPZ；缓存路径导出首层缓存样本并检查有限值。导出不是packed checkpoint，缓存样本不是整模型可部署导出。embedding/lm_head保持FP32（缓存类路径的全部权重保持原样）。CPU FP32执行，未证明内存压缩、加速或论文精度。

环境：macOS 26.6.2、Apple M4、16 GiB内存、arm64 CPU，Python 3.9.6，NumPy 2.0.2（Accelerate），torch 2.8.0，transformers 4.57.6，safetensors 0.7.0；CUDA/MPS均不可用，torch线程4。复用 Hugging Face 官方 Qwen/Qwen3-0.6B 缓存快照 `c1899de289a04d12100db370d81485cdf75e47ca`，离线加载真实权重，未使用mock。

真实校准仅两条文本：`Solve 17 + 25 step by step.` 与 `Explain why the sky is blue.`；去padding实际收集21个有效token，每层上限32个，远少于论文长语料校准，不能据此得出精度结论。输出含逐层有效token数、误差与导出路径。

从仓库根目录实际执行（每篇命令单独退出码检查）：

```sh
/usr/bin/python3 scripts/quantization/2611.39003/demo.py --mode synthetic
HF_HUB_OFFLINE=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
QWEN_MODEL_PATH=/Users/lipengcheng/.cache/huggingface/hub/models--Qwen--Qwen3-0.6B/snapshots/c1899de289a04d12100db370d81485cdf75e47ca \
/usr/bin/python3 scripts/quantization/2611.39003/demo.py --mode qwen
/usr/bin/python3 scripts/quantization/test_quantization_reproductions.py
PYTHONPYCACHEPREFIX=/private/tmp/quant_pycache /usr/bin/python3 -m compileall -q scripts/quantization
```

共享测试包含零点符号/末组、GPTQ对角参考、CMPQ协方差、预算不可行、Nest有符号前缀、矩形QAT、加权低秩、NVFP4双肢和稳定KL/QNP公式、旁路秩和共同平移softmax不变性（共12项）；12项核心测试与10个synthetic demo均通过；后者以独立子进程检查退出码及非有限输出。数值警告：本机NumPy/Accelerate部分matmul会打印浮点警告；验证同时检查实际权重/logits有限值，未将警告隐藏或当成精度通过证据。

完整临时日志在 `/private/tmp/qwen_2611.39003.log`，诊断导出在 `/private/tmp/quant_review_20261202/2611.39003/`；这些本机临时文件不提交。量化使用浮点fake-quant数值模拟，除非上文明确说明，否则不包含专用低比特算子、checkpoint重载或任务基准。
