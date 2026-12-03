# 2612.01198 — NeuroBlu：FP8/NVFP4 医疗抽取模型部署量化

## 算法范围

对应分析文件在 `papers/<对应月份>/quantization/2612.01198/tech_analysis.md`。
本目录是论文核心数值机制的**诊断级复现**，不是完整论文复现；所有量化均用浮点 fake-quant 数值模拟，未包含专用低比特 kernel、打包 checkpoint 或论文完整基准。

## 运行环境

macOS 26.6.2、Apple M4、16 GiB 内存、arm64 CPU；Python 3.9.6、NumPy 2.0.2；真实模型路径用 torch 2.8.0、transformers 4.57.6、safetensors 0.7.0。CUDA/MPS 不可用，torch 线程 4。Qwen3-0.6B 使用本机 Hugging Face 快照 `c1899de289a04d12100db370d81485cdf75e47ca` 离线加载，未使用 mock。

## 实际运行：synthetic

```text
weight_rel_err: fp8=0.008965, nvfp4=0.092135 — NVFP4 误差约 10x FP8
activation_rel_err: fp8=0.035862, nvfp4=0.095345
theoretical_size_ratio_vs_bf16: fp8=2.0x, nvfp4≈3.76x (论文实测 50.31GB→27.03GB fp8 / 16.62GB nvfp4，吞吐 1.5x/2.1x)
non_inferiority_proxy: fp8 误差远低于 3 点 F1 边际对应阈值 → 类比论文 7/8 字段非劣；nvfp4 误差大 → 类比论文 4/8 字段非劣（change reasons 掉精度）
```

## 实际运行：真实 Qwen3-0.6B（CPU FP32）

进程退出码：0；耗时 158.88 秒。
量化线性层：196；权重元素：440,401,920；cache.update 调用：0。
相对参考 logits 误差：0.4787059。
贪心生成序列末尾 4 个 token IDs：[14822, 220, 16, 25]。
诊断导出：`/private/tmp/quant_review_20261203/2612.01198`；范围：NVFP4-style weight quantization (E2M1 two-limb, block-shared scale) on 196 decoder Linear layers. No MedGemma/medical evaluation; FP8 comparison documented in synthetic mode. Diagnostic port only.

该模式在 196 个 decoder Linear（lm_head 除外）或全部 28 层 KV cache 写入处执行本目录算法，随后做前向 logits 误差与 4 token 贪心生成检查。真实校准仅两条短提示，每层最多 32 个有效 token，不能据此得出论文任务精度、内存压缩或加速结论。

## 命令

```sh
/usr/bin/python3 scripts/quantization/2612.01198/demo.py --mode synthetic
HF_HUB_OFFLINE=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
QWEN_MODEL_PATH=/Users/lipengcheng/.cache/huggingface/hub/models--Qwen--Qwen3-0.6B/snapshots/c1899de289a04d12100db370d81485cdf75e47ca \
QUANT_EXPORT_ROOT=/private/tmp/quant_review_20261203 \
/usr/bin/python3 scripts/quantization/2612.01198/demo.py --mode qwen
/usr/bin/python3 scripts/quantization/test_quantization_reproductions.py
```

共享测试覆盖核心公式、GHA 非 2 幂维度回归与 10 篇 synthetic demo；数值警告来自本机 NumPy/Accelerate matmul 后端，验证同时检查实际权重、缓存与 logits 为有限值，不把警告隐藏或当成精度通过证据。
