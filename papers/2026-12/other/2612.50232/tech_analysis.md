# Cache Complete Cone Prefill for Local-Attention Decoders

- **arXiv ID**: 2612.50232
- **v1 提交日期**: 2026-12-31（cs.LG）
- **分析级别**: 基础分析（other，prefill 加速/局部注意力）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 局部注意力 decoder 的 prefill 中，部分计算既不影响下一个 token 也不影响任何后续 token——如何免训练、免校准地精确跳过。
- **一句话总结**: C3P 从请求的 logits 与后续解码读取的缓存状态反向追踪依赖，只执行"完全锥形"内的计算；证明其在实数算术下精确复现两者且在只删原始操作的调度中最小，并给出每层需处理位置数的闭式表达；A100 上 BF16 Mistral-7B prefill 延迟较已做 final-layer slicing 的 FlashAttention-2 基线最多降 10.6%，且在 vLLM 内与 MoE 混合模型上同样有效、随 prompt 变长收益增大。

## 方法要点

1. **反向依赖追踪**：从输出 logit 与缓存读取状态出发确定必要计算锥。
2. **精确性与最小性证明**：实数算术下零误差，且为只删操作的调度中最小。
3. **闭式开销模型**：prompt 长度、注意力窗、模型深度决定节省量的解析表达。

## 关键结果与一句话评价

Mistral-7B prefill 最多加速 10.6%，vLLM 内保持，收益随 prompt 长度增长。一句话评价："哪些 prefill 计算对未来完全无影响"的精确刻画干净优雅，闭式表达让收益可预测，是推理加速中少见的可证明工作。
