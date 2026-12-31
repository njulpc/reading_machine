# Bifocal: Decoupled Near-Private and Far-Shared KV Drafting for Long-Context Speculative Decoding

- **arXiv ID**: 2612.47059
- **v1 提交日期**: 2026-12-29（cs.CL）
- **分析级别**: 基础分析（other，投机解码/KV 共享）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 长上下文投机解码的内存-上下文权衡——O(1) 滑窗草稿丢远端证据，全历史草稿的 O(L) KV 挤占并发。
- **一句话总结**: BIFOCAL 草稿只保 O(1) 近端私有 ring，远端直接从目标 KV cache 读取（一个目标层做无参数选择器），MLA 目标上近远共享压缩布局；GQA 目标上近远子空间不齐会饿死末层远端注意力，故引入 BIFOCAL-ANCHOR（在目标 KV 基上学习局部残差对齐），128K 下私有草稿 KV 削减 >99.6% 且无需 host offload。

## 方法要点

1. **双焦解耦**：近端 O(1) ring + 远端共享目标 KV，一个目标层充当无参数选择器，MLA 草稿近远共用一份压缩状态。
2. **GQA 障碍与 ANCHOR**：朴素拼接独立私有/目标 KV 在 GQA 的单一 softmax 中会稀释远端注意力；ANCHOR 用目标 KV 基上的学习局部残差对齐近远子空间。
3. **批大小警觉**：MLA 草稿在大批下有计算开销，工程上需按负载选择设计。

## 关键结果与一句话评价

LongCat-Flash-Lite：五个长上下文检索/agent 基准上接受率最高，96 路并发 64K–128K 请求比 host offload 的 HiDraft 更快；Qwen3-4B/8B 上 ANCHOR 在八个基准表现强劲且 128K 并发效率更高。一句话评价：与 LEND（同日窗口）异曲同工地"借目标之 KV"，但 BIFOCAL 系统回答了 MLA/GQA 两种注意力的工程细节，两者共同指向"草稿不必拥有远端记忆"的范式转移。
