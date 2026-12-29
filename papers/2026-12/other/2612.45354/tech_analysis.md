# DSparse: Long-Context KV Retrieval for Parallel Speculative Decoding

- **arXiv ID**: 2612.45354
- **提交日期**: 2026-12-29（v1，abs 页 Submission history，2026-12-29 02:48）
- **主分类**: Computation and Language (cs.CL)；交叉 Machine Learning (cs.LG)
- **分析日期**: 2026-12-30
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要，未读全文；具体数值以摘要声明为准。

## 核心速览

- **研究主题**: 并行投机解码中 drafter 的长上下文稀疏检索：离线选出的 4 个 target 注意力头定位与即将到来的续写匹配的 KV 片段，drafter 在局部窗口之外稀疏检索。
- **一句话总结**: DSparse 把检索到的 key 旋转位置对齐到 draft 槽位、每轮每 draft 层最多 attend 32 个检索条目；三个 target 模型上 greedy 平均接受长度较 DFlash 2 提升 14.9–21.2%，单请求解码加速 11.5–19.2%（六个长上下文/agentic 基准平均）。

## 方法要点

1. **头选择信号**: 少量 target 注意力头偏好 attend 其后续 token 与即将生成内容匹配的位置，且信号在 drafting 开始前可得。
2. **位置对齐**: 检索 key 的 RoPE 位置对齐到即将到来的 draft 槽位，使检索条目可直接参与 attention。
3. **预算约束稀疏检索**: 每 draft 层每轮至多 32 个检索条目，叠加在局部窗口之上。

## 关键结果与一句话评价

- 接受长度 +14.9–21.2%（vs DFlash 2），解码加速 11.5–19.2%；Qwen3.5-9B 分析显示增益集中在匹配续写超出局部窗口的情形。
- **一句话评价**: 把投机解码 drafter 的上下文瓶颈从"全量 cache"改为"离线选头 + 稀疏检索"——接受率提升机制解释清晰。
