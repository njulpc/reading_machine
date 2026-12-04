# DriveSink: Visual Token Compression with Attention-Sink Compensation for Driving MLLMs

> arXiv: 2612.05634 ｜ v1: 2026-12-03 ｜ 主分类: cs.CV ｜ 证据边界: 基于摘要与 abs 页，未精读全文。

## 核心速览

- **研究主题**：自动驾驶 MLLM 的多相机长视频视觉 token 压缩——现有"保留高排名 token、丢弃其余"的方法会丢掉散落的互补场景上下文。
- **一句话总结**：DriveSink 把 token 压缩拆成"选择"与"补偿"两支：压缩支按统一相关性分数（token 效用 + 跨视角场景重要性）保留多样且任务相关的 token，sink 支把被丢弃 token 的信息总结进 BOS attention sink——即使只用 10%–25% 视觉 token 也能稳健工作，prefill 加速最高 3.19× 且额外开销可忽略。

## 研究背景与动机 (Background & Motivation)

自动驾驶 MLLM 的输入是多个高分辨率相机的长视频，编码出的视觉 token 序列极长，算力和延迟都吃不消。现有 token 压缩方法按重要性排名保留 top token——但驾驶场景的信息是"分散互补"的：单个被丢的 token 排名不高，丢掉的 token 集合却集体编码了场景上下文（路沿、远处车辆、交通灯），对驾驶推理仍然有价值。DriveSink 的动机：压缩时**不要只"选"，还要"补偿"**——把丢弃 token 的残余信息注入一个所有 token 都会注意到的位置（BOS sink）。

## 核心方法与创新点 (Methodology & Innovations)

1. **选择/补偿双分支架构**：压缩分支做常规的高分 token 保留；attention-sink 分支独立地把剩余 token 的信息汇总进 BOS 位置——两个分支解耦设计，互不干扰。
2. **统一相关性分数**：结合 token 效用（utility）与跨视角场景重要性（view-wise scene importance），既选任务相关的、又保持跨相机覆盖的多样性。
3. **激进压缩比下的信息保全**：10%–25% 保留率（很激进）下，sink 分支保住被丢弃 token 的集体信息——这是与"丢了就丢了"的基线方法的本质区别。
4. **低开销**：sink 汇总的额外计算可忽略（negligible additional overhead）。

## 实验设计与结果 (Experiments & Results)

- **设置**：四个自动驾驶基准；指标为下游性能与 prefill 加速。
- **关键数字**：
  - 在 **10%–25%** 视觉 token 保留率下维持稳健性能；
  - prefill 加速最高 **3.19×**。

## 局限性与未来展望 (Limitations & Future Work)

- sink 汇总的容量有限：当丢弃 token 极多（<10%）时，sink 的"有损摘要"可能成为瓶颈，摘要质量的定量分析缺失。
- 相关性分数里的"场景重要性"依赖驾驶先验（跨视角关联），向非驾驶多相机场景迁移需要重新设计。
- 摘要未给出与检索增强式压缩（保留稀疏 anchor + sink）的对比；长时序（分钟级）视频上的 sink 信息累积漂移未知。

## 学术启发 (Takeaways for My Research)

1. **"attention sink 作为压缩信息汇"**是值得借鉴的机制：sink 是所有 token 的公共注意力汇聚点，天然适合充当"被丢弃信息的公告板"——对 LLM 长上下文 KV 压缩（把丢弃 token 统计信息写入 sink token 的 KV）有直接对应物。
2. **选择/补偿解耦**的设计哲学优于"选的时候尽量选全"：补偿支路的存在让选择支路可以激进，整体架构更可扩展。
3. 多相机跨视角重要性聚合的思路可推广到多文档 RAG 的 chunk 选择——跨源多样性应显式进入打分器。
