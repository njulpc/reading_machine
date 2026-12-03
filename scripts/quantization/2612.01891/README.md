# 复现：arXiv:2612.01891 TranscribePsy-250M（Q8_0 on-device 路线）

## 论文方法
250M 多语种 ASR 模型的 on-device 构建：Q8_0 GGUF（llama.cpp 8-bit 格式 —— 每 32
元素一块的对称 INT8 + FP32 scale）与 6-bit palettized Core ML。GGUF 在六款手机上
RTF 0.026~0.075，WER 8.02（Open ASR Leaderboard）领先同尺寸模型。

## 本 demo 实现（demo.py）
- 按 Q8_0 规格（block=32、对称 INT8、FP32 scale、沿输入维分组）fake-quant Qwen3-0.6B
  全部 Linear 权重；
- 对比量化前后：权重字节（FP32 / 论文等价 FP16 基线）、下一 token 一致率、logit KL、
  末位 logits 余弦相似度。

## 运行
```bash
python demo.py   # CPU，约 10 秒（含模型加载）
```

## 环境
`/usr/bin/python3`，torch 2.8.0，transformers 4.57.6；共享工具 `../_common/qd_utils.py`。

## 实跑结果（2026-12-04，CPU）
- 权重：FP32 2383.9MB → Q8_0 670.5MB（3.56x；相对 FP16 基线 1.78x —— 与论文 INT8
  "约减半权重"一致方向）；
- 精度：一致率 1.00、KL 0.00482、余弦 0.99988 —— Q8_0 在 LLM 上几乎无损，与论文
  "INT8 构建精度基本无损"一致。

## 结论与限制
复现了 Q8_0 的内存收益（~2x vs FP16）与几乎无损的精度。论文的 WER（8.02）与手机 RTF
依赖其 250M 语音识别模型与 GGUF/Core ML runtime，超出本 demo；fake-quant 在 CPU 上
无 INT8 kernel，**速度收益不作宣称**（如实注明）。
