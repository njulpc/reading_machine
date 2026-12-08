# An Outdated Tokenizer Setting Overstates RMU Unlearning on Tiny Aya

- **arXiv ID**: 2612.10024
- **提交日期**: 2026-12-06（v1，abs 页 Submission history）
- **主分类**: cs.CL（机器遗忘审计 / 量化部署失效）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: RMU（representation mismatch unlearning）在 Tiny Aya 上的审计失效：过时 tokenizer 设置夸大遗忘效果，4-bit 量化部署使遗忘"复发"。
- **一句话总结**: 机器遗忘模型通常在单 checkpoint、fp16、单 tokenizer 下审计一次，而部署是 4-bit 且 tokenizer 加载方式不同；Kaggle 旧副本把 tokenizer_class 设为 CohereTokenizerFast（2026-09-30 前），transformers v5 不按官方 PreTrainedTokenizerFast 预 tokenize；在过时设置下遗忘并通过审计的运行在 WMDP-bio（1,273 题四选一，越低越好，随机 25%）上默认层 5-7 得 39.4%，经官方 tokenizer 加载后 50.8%——16 个有效运行全部复发；层 3-5 的 16 个运行 0 复发（35.6%→36.8%）但层非原因；压缩是较小风险：109 个有效运行中 107 个在两种 4-bit 格式下保持遗忘。

## 研究背景与动机 (Background & Motivation)

- 机器遗忘目标是移除危险知识（WMDP 基准）同时保持通用能力；模型通常 fp16、单 tokenizer 审计一次。
- 部署改变两者：用户跑 4-bit 文件，且 tokenizer 副本可能不同。
- Cohere 的 HF 仓库自 2026-09-30 改为 PreTrainedTokenizerFast（官方）；Kaggle 旧副本仍写 CohereTokenizerFast；2026-11-26 时 Kaggle 副本与 418 个派生 HF 仓库（64,619 次下载）仍带旧设置。

## 核心方法与创新点 (Methodology & Innovations)

1. **双设置审计**: 同一运行分别在过时与官方 tokenizer 设置下评分。
2. **预注册多选提示测试**: 默认层 5-7、层 3-5 分层评估。
3. **压缩对照**: 两种 4-bit 格式下的遗忘保持率。
4. **传播范围量化**: 418 派生仓库、64,619 下载。

## 实验设计与结果 (Experiments & Results)

- **复发**: 默认层 5-7，16/16 复发（39.4%→50.8%）。
- **层 3-5**: 0/16 复发（35.6%→36.8%），但层非因果（Tiny Aya Base 两层都升）。
- **4-bit**: 107/109 保持遗忘。
- **MMLU 损失 <3 点**的探索性分析。

## 局限性与未来展望 (Limitations & Future Work)

- 限于 RMU/Tiny Aya 单一方法-模型对，其他遗忘方法（GA、NPO）待验。
- tokenizer 设置如何具体改变 WMDP-bio 多选分数的机制（tokenization 路径差异）未完全拆解。
- 层 3-5 无复发的因果解释缺失。

## 学术启发 (Takeaways for My Research)

1. **"审计-部署鸿沟"威胁所有压缩结论**: 遗忘在审计设置成立、部署即失效——量化/剪枝论文必须在部署真实条件下重新评估，而非仅审计条件。
2. **tokenizer 设置是隐性变量**: 与 10185（量化-谄媚）、10488（风格污染）同属"非权重因素改变行为"家族，提示模型行为评估需固定完整配置栈。
3. 4-bit 保持遗忘（107/109）是罕见的正面结果：量化有时不改变安全属性——值得系统研究"何时量化保持/破坏安全"。
