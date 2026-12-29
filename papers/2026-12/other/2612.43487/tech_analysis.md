# Learning to Correct Attention Output for Key-Value Cache Merging

- **arXiv ID**: 2612.43487
- **提交日期**: 2026-12-27（v1，abs 页 Submission history，2026-12-27 20:11）
- **主分类**: Machine Learning (cs.LG)；交叉 Computer Vision (cs.CV)
- **分析日期**: 2026-12-30
- **分析级别**: 基础分析（other）
- **证据边界**: 本分析基于 arXiv 摘要，未读全文；具体数值以摘要声明为准。

## 核心速览

- **研究主题**: KV cache 合并（multi-token merge）时注意力输出的修正：闭式修正随合并数增加退化，本文学习残差修正并对 value-key 协方差做低秩近似。
- **一句话总结**: score 端用每层小网络基于 query、合并 token 低阶统计与 slot 隐码给闭式解加学习残差；value 端用低秩近似的 value-key 协方差修正项，slot 可在合并中增量更新——cache 压到 10% 时在 MLLM 长视频问答与 LLM 基准上超所有合并/驱逐基线。

## 方法要点

1. **score 学习残差**: 小网络输入 query + 合并 token 低阶统计 + slot key 隐码，修正均值 key 打分的闭式解。
2. **value 协方差修正 + 低秩近似**: 修正项依赖过大的 value-key 协方差矩阵，用低秩近似存储并随合并增量更新。
3. **方法定位**: 改进既有闭式两 token 合并修正，重点解决多 token 合并退化。

## 关键结果与一句话评价

- cache 10% 时全面超合并与驱逐基线（2 MLLM × 3 长视频问答基准 + LLM 基准）。
- **一句话评价**: "闭式解 + 学习残差 + 低秩增量更新"的组合务实——把不可扩展的精确修正变成可随合并增长的近似修正。
