# Share the Cache, Rewrite the State: Early-Exit Prefill for Hybrid Linear-Attention LLMs

- **arXiv ID**: 2612.50393
- **v1 提交日期**: 2026-12-31（cs.CL）
- **分析级别**: 基础分析（other，KV cache/预填充加速）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 混合线性注意力模型的长上下文 prefill 加速——跨层缓存共享在 full-attention 上可行（双线性读出可吸收层间 KV 差异），但线性注意力状态是有损压缩、读出无法恢复丢弃信息，直接共享会掉质量。
- **一句话总结**: HyBridge 让 full-attention 层共享 KV cache、线性注意力层独立重写自己的状态，prefill 在中间层提前退出、KV cache 减半；SGLang 实现 1M 上下文 1.95× prefill 加速、在线吞吐 1.83×；1B–9B 四规模语言建模损失一致低于 iso-compute 基线，并扩展到 32B。

## 方法要点

1. **非对称共享**：注意力层共享、线性层重写状态。
2. **提前退出 prefill**：在切分层退出，后续层只处理生成 token。
3. **系统实现**：SGLang 引擎集成，1M 上下文验证。

## 关键结果与一句话评价

1M 上下文 1.95× prefill、1.83× 在线吞吐；四规模损失低于 iso-compute 基线。一句话评价：把"状态有损、KV 无损"的不对称性作为设计约束是混合架构推理的正确抽象；与 HyBridge 类似的"共享+重写"思路可推广到任意异构层堆叠。
