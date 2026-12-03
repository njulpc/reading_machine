# Laying Off Experts: Domain-Conditioned Pruning of Mixture-of-Experts Models

- **arXiv ID**：2612.01722
- **论文标题**：Laying Off Experts: Domain-Conditioned Pruning of Mixture-of-Experts Models
- **作者**：Raman、Yang、Rawassizadeh
- **领域分类**：pruning（剪枝）
- **v1 提交时间**：2026-12-01 12:57:11 UTC，即北京时间 2026-12-01 20:57:11
- **证据范围**：arXiv 摘要页与官方 PDF 全文（该论文未提供官方 HTML 全文，已用 pypdf 提取 PDF 文本核对数字）
- **原文链接**：https://arxiv.org/abs/2612.01722

## 1. 核心速览

- **研究主题**：MoE 专家领域专门化的实证检验与领域条件剪枝：OLMoE-1B-7B 在生物医学/法律/通用文本上的路由分歧、多比率剪枝与组级消融
- **一句话总结**：用 activation rate 与 REAP 两种 saliency 评分，重采样噪声下限检验逐层路由分歧：生物医学与法律路由在每一层都与通用文本及彼此显著发散；均匀分配下去除某领域自有排序 25% 专家，领域内 PPL 仅升 7%-15%（随机剪枝约 +52%）；但准确率在 25% 去除时低 7-13 分——PPL 小升不保证任务精度；物理剪枝内存近似按专家比例下降、每 token 算力不变

## 2. 研究背景与动机 (Background & Motivation)

模型剪枝通过移除冗余参数、专家或 token 来降低存储与算力，但在 LLM 时代面临新挑战：剪枝带来的损失往往被聚合指标掩盖，领域专门化、证据保持与任务精度之间的脱节使“剪多少、剪哪里、如何验收”成为开放问题。稀疏性还必须在真实硬件与解码流程中转化为实测收益，否则只是理论 FLOPs。

针对这一问题，本文聚焦：MoE 专家领域专门化的实证检验与领域条件剪枝：OLMoE-1B-7B 在生物医学/法律/通用文本上的路由分歧、多比率剪枝与组级消融。论文摘要要点如下：

> Whether the experts of sparse Mixture-of-Experts (MoE) language models specialize by domain is debated. We study OLMoE-1B-7B with disjoint biomedical, legal and general-text corpora, using two saliency scores, activation rate and REAP. We test layer-wise routi……

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 两种 saliency 评分：activation rate 与 REAP，对专家重要性排序
2. 路由分歧检验：逐层对比重采样噪声下限（null-tested），排除随机波动解释
3. 领域条件剪枝：按某领域自有排序以 2%-50% 比率去除专家
4. 组级消融：去除路由定义的领域专家组 vs 匹配对照组，验证因果性
5. 物理剪枝内存测量（区别于逻辑屏蔽）

## 4. 实验设计与结果 (Experiments & Results)

- 生物医学与法律路由在每一层都与通用文本及彼此发散——MoE 专家确有领域专门化
- 去 25% 领域自有排序专家：领域内 PPL +7%-15%（随机 +52%），去领域自有专家组使 PPL 升幅为匹配对照的 2-15 倍
- 准确率：12.5%-16% 去除多数情况无明显损失，25% 时低 7-13 分——PPL 与准确率脱节
- 物理剪枝内存近似按去除专家比例下降，每 token 算力不变

## 5. 局限性与未来展望 (Limitations & Future Work)

- 单一 MoE 测试床（OLMoE-1B-7B-0924），其他 MoE 未验证
- 三领域语料设计，领域数与划分粒度受限
- PPL 与任务准确率脱节——压缩验收指标选择存疑
- 25% 比率时准确率掉 7-13 分，实用压缩上限有限

## 6. 学术启发 (Takeaways for My Research)

1. MoE 专家领域专门化真实存在（每层路由发散，非噪声）
2. 领域条件剪枝远优于随机（PPL +7-15% vs +52%），但 PPL 不是任务精度的充分代理——验收要双指标
3. 组级消融（2-15 倍 PPL 差异）比单专家排序更能证明因果专门化
