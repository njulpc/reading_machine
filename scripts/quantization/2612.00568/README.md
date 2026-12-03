# 2612.00568 — RFS：旋转 Fourier 代理梯度学习量化尺度

## 算法范围

对应分析文件在 `papers/<对应月份>/quantization/2612.00568/tech_analysis.md`。
本目录是论文核心数值机制的**诊断级复现**，不是完整论文复现；所有量化均用浮点 fake-quant 数值模拟，未包含专用低比特 kernel、打包 checkpoint 或论文完整基准。

## 运行环境

macOS 26.6.2、Apple M4、16 GiB 内存、arm64 CPU；Python 3.9.6、NumPy 2.0.2；真实模型路径用 torch 2.8.0、transformers 4.57.6、safetensors 0.7.0。CUDA/MPS 不可用，torch 线程 4。Qwen3-0.6B 使用本机 Hugging Face 快照 `c1899de289a04d12100db370d81485cdf75e47ca` 离线加载，未使用 mock。

## 实际运行：synthetic

```text
sym_rtn_4bit_err=0.09537
lsq_4bit_STE: final_err=0.08946 (vs sym_rtn 0.09537)
lsq_4bit_RFS(M=2): final_err=0.08917 (vs sym_rtn 0.09537)
rfs_grad_M0: min=1.000, max=1.000, mean=1.000
rfs_grad_M1: min=0.875, max=1.125, mean=0.994
rfs_grad_M2: min=0.875, max=1.250, mean=1.000
rfs_grad_M3: min=0.875, max=1.375, mean=0.994
rfs_vs_ste_err_reduction=0.3% — RFS 代理梯度与 STE 的收敛差异（正值为 RFS 更优）
outlier_case: rfs=0.17374, ste=0.17373 — outlier 通道下两种梯度差异缩小（局限）
```

## 实际运行：真实 Qwen3-0.6B（CPU FP32）

进程退出码：0；耗时 284.16 秒。
量化线性层：196；权重元素：440,401,920；cache.update 调用：0。
相对参考 logits 误差：0.4283417。
贪心生成序列末尾 4 个 token IDs：[2014, 653, 419, 11]。
诊断导出：`/private/tmp/quant_review_20261203/2612.00568`；范围：RFS-gradient LSQ per-group scale learning (M=2 truncation) applied to 4bit weight quantization on 196 decoder Linear layers. Diagnostic port only.

该模式在 196 个 decoder Linear（lm_head 除外）或全部 28 层 KV cache 写入处执行本目录算法，随后做前向 logits 误差与 4 token 贪心生成检查。真实校准仅两条短提示，每层最多 32 个有效 token，不能据此得出论文任务精度、内存压缩或加速结论。

## 命令

```sh
/usr/bin/python3 scripts/quantization/2612.00568/demo.py --mode synthetic
HF_HUB_OFFLINE=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
QWEN_MODEL_PATH=/Users/lipengcheng/.cache/huggingface/hub/models--Qwen--Qwen3-0.6B/snapshots/c1899de289a04d12100db370d81485cdf75e47ca \
QUANT_EXPORT_ROOT=/private/tmp/quant_review_20261203 \
/usr/bin/python3 scripts/quantization/2612.00568/demo.py --mode qwen
/usr/bin/python3 scripts/quantization/test_quantization_reproductions.py
```

共享测试覆盖核心公式、GHA 非 2 幂维度回归与 10 篇 synthetic demo；数值警告来自本机 NumPy/Accelerate matmul 后端，验证同时检查实际权重、缓存与 logits 为有限值，不把警告隐藏或当成精度通过证据。
