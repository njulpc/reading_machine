# Distilling Language Knowledge Across Generative Processes (CrossDLM)

> arXiv: 2612.03006 ｜ v1: 2026-12-02 ｜ 主分类: cs.CL ｜ 证据边界: 基于摘要与 abs 页，未精读全文。

## 核心速览

- **研究主题**：从自回归（AR）教师向扩散语言模型（DLM）学生蒸馏时的"生成过程失配"——AR 教师从左前缀预测，DLM 学生用双侧上下文重建缺失文本。
- **一句话总结**：CrossDLM 用教师的序列级分数在"后续文本上下文"中评估候选 token，为双向重建提供监督（纳入可见证据 + 对未决内容的不确定性建模）；教师计算在 token 候选间共享、对少量学生生成的 completion 聚合，使监督实用化；配合 on-policy 自蒸馏，每个模型仅约 0.10B rollout token 即把 AR checkpoint 转成 DLM，全面超越 causal-prefix 蒸馏。

## 研究背景与动机 (Background & Motivation)

扩散语言模型（DLM）可并行生成文本，但强 DLM 多靠从 AR 教师蒸馏获得语言能力。已有工作用 causal-prefix 监督——让学生模仿教师的"给定左前缀的下一 token"分布。这忽视了两种生成过程的本质差异：AR 教师只看左前缀，DLM 学生却**同时看左右双侧上下文**来重建缺失部分。在双向上下文下，"下一个 token"的监督信号是错位的：学生看到的可见后续文本会改变候选 token 的合理概率。CrossDLM 要解决的正是这个监督错位问题。

## 核心方法与创新点 (Methodology & Innovations)

1. **跨生成过程的序列级监督**：用教师的 sequence-level scores（而非单步 next-token 分布）在**后续文本存在**的上下文中评估候选 token——监督信号天然匹配 DLM 的双向重建。
2. **双向重建的不确定性建模**：监督同时纳入可见证据与对未决（unresolved）内容的不确定性——教师的分数是在"部分已知、部分未知"的混合状态下计算的。
3. **计算实用化设计**：（a）教师计算在 token 候选之间共享；（b）只对少量学生生成的 completion 做聚合——避免为每个候选单独跑教师。
4. **on-policy 自蒸馏**：学生从自己的 rollout 中生成训练数据；整个转换每模型仅约 **0.10B** 生成 token。

## 实验设计与结果 (Experiments & Results)

- **设置**：多个基准与模型家族上的 AR→DLM 转换。
- **关键数字**：每个模型约 **0.10B** rollout token；在一系列基准与模型家族上**全面超过 causal-prefix 蒸馏**（摘要未给出逐基准数字表）。

## 局限性与未来展望 (Limitations & Future Work)

- 依赖教师的序列级打分质量：教师本身在长程依赖上的弱点会传入 DLM 学生。
- 0.10B token 仍不小：对小规模实验者仍有成本；"少量 completion 聚合"的样本复杂度与方差未分析。
- 只验证 AR→DLM 单向转换；DLM→AR、DLM→DLM 的跨过程蒸馏未涉及。

## 学术启发 (Takeaways for My Research)

1. **"监督信号必须匹配学生的生成过程结构"**是蒸馏的普适原则——casual-prefix 监督对双向学生错位，这一诊断方法（分析教师/学生的信息集差异）可推广到任何异构蒸馏（AR→扩散视频、LLM→VLA）。
2. **序列级分数代替逐 token KL** 是高质量监督的方向：教师打分聚合比逐 token 模仿更鲁棒——对 Qwen3 蒸馏类任务，可用教师对完整候选序列的 logprob 做拒绝采样/排序监督。
3. 教师计算共享+聚合是低成本蒸馏的关键工程设计，复现时应优先实现"一次教师前向、多处复用"。
