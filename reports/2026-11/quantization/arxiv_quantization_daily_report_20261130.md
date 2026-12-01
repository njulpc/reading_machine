# arXiv 模型压缩论文日报（2026-11-30）

- **运行日期**：2026-12-01（Asia/Shanghai）
- **检索窗口**：2026-11-28、2026-11-29、2026-11-30 三个完整本地自然日
- **日报主日期**：2026-11-30
- **主数据源**：arXiv 官方分类 HTML 页面、摘要页 Submission history 与官方 HTML 全文；未使用 arXiv 官方 API
- **窗口相关论文**：13 篇；历史重复 0 篇；本次新增 **13 篇**
- **分类分布**：quantization 1、pruning 2、knowledge_distillation 6、other 4

## 1. 检索范围、日期口径与覆盖证据

### 1.1 日期口径

每篇候选均打开 `https://arxiv.org/abs/<id>`，读取 Submission history 中 **v1 的真实 UTC 提交时间**，再转换为 Asia/Shanghai。公告日期不代替 submittedDate。本批 13 篇均在 2026-11-27 16:27:07–18:59:26 UTC 提交，对应北京时间 **2026-11-28 00:27:07–02:59:26**，因此归入 11 月 28 日，而不是直接按 `/new` 的 Monday, 30 November 公告分组归档。

逐日语义筛选结果：

| 本地自然日 | 原始相关数 | 历史重复数 | 本次新增数 | 说明 |
|---|---:|---:|---:|---|
| 2026-11-28 | 13 | 0 | 13 | 全部完成摘要页、全文与分析核验 |
| 2026-11-29 | 0 | 0 | 0 | **截至运行时 arXiv 官方网页未检出** |
| 2026-11-30 | 0 | 0 | 0 | **截至运行时 arXiv 官方网页未检出** |
| **合计** | **13** | **0** | **13** | 零结果不表示对公开论文作绝对不存在断言 |

### 1.2 分类页完整扫描

完整读取五个分类的 `/new` 与 `/recent?skip=0&show=2000`，覆盖 new submissions、cross-lists 和 replacements；对扫描条目读取标题与摘要，按模型压缩语义筛选，关键词仅用于复核。`/recent` 的 show=2000 覆盖均从 Mon 30 Nov 延伸至 Mon 23 Nov，包含窗口外 11 月 26 日条目作为阳性对照。

| 分类 | `/new` 页面显示总条目 | `/new` 入口 | `/recent` 覆盖 |
|---|---:|---|---|
| cs.LG | 635 | https://arxiv.org/list/cs.LG/new | `skip=0&show=2000`，Mon 30 Nov–Mon 23 Nov |
| cs.CL | 301 | https://arxiv.org/list/cs.CL/new | 同上 |
| cs.CV | 604 | https://arxiv.org/list/cs.CV/new | 同上 |
| cs.AI | 656 | https://arxiv.org/list/cs.AI/new | 同上 |
| cs.AR | 26 | https://arxiv.org/list/cs.AR/new | 同上 |

扫描合计得到 1,655 个唯一 ID；其中 new/cross 唯一 ID 为 1,084 个。窗口外阳性对照包括 CommitQuant（[2611.35760](https://arxiv.org/abs/2611.35760)）：其 v1 为 2026-11-26，虽属于模型量化且能在页面中检出，但因不在三天窗口内被排除，说明日期过滤没有把抓取失败误写成零结果。

## 2. 历史去重审计

- `git fetch --prune origin` 成功，完整枚举并扫描 **56 个** `origin/feature/arxiv-daily-*` 历史远端分支。
- 从各分支真实 `papers/**/<arxiv_id>/tech_analysis.md` 提取并规范化 ID，得到 **76 篇历史已分析论文**。
- 历史 metadata 交叉核验得到 272 个 ID，但其中 **196 个只有 metadata、没有真实 tech_analysis.md**，未被视为已完成。
- 当前运行创建前，远端不存在 `feature/arxiv-daily-2026-12-01`，不属于误算历史分支的续跑。
- 三天窗口内先跨日期、分类和关键词去重，再与 76 篇历史集合比较：`excluded_duplicate_ids=[]`。
- 最终 13 个规范化 ID 与历史集合的交集为 **空集**；没有仅凭 origin/main 或昨日分支判重。

## 3. 本次新增论文与一句话结论

| ID | 实际 v1 本地日期 | 分类 | 标题 | 一句话结论 |
|---|---|---|---|---|
| [2611.37705](https://arxiv.org/abs/2611.37705) | 2026-11-28 | pruning | REE-BoN: Efficient Best-of-N Scoring via Depth-wise Retrieve-Rerank | 沿奖励模型深度做浅层检索、深层重排，在 20 个配置上平均减少 41% 评分 FLOPs，且 17/20 配置的选择质量损失不超过 1%。 |
| [2611.37710](https://arxiv.org/abs/2611.37710) | 2026-11-28 | other | Learning Dual-Continuous-Time Schedules for Diffusion Caching | 用双 simplex 时间线联合学习 full/cached 计算位置与交叉顺序，八种设置均改善 LPIPS/SSIM，并加速 1.33–2.62×。 |
| [2611.37711](https://arxiv.org/abs/2611.37711) | 2026-11-28 | knowledge_distillation | SANA-Video 2.5: Scaling Hybrid Linear Attention for Efficient Audio-Video Generation | 142M 适配器配合 Gauss–Newton pullback 实现跨潜空间少步蒸馏，4 步学生在单 GB200 上 2.9 秒生成 5 秒 768p 带声音视频。 |
| [2611.37727](https://arxiv.org/abs/2611.37727) | 2026-11-28 | knowledge_distillation | Granite Docling V2: Technical Report | 40→24 层剪枝、top-k logit 蒸馏、紧凑 DocLang 和 MTP 共同提升文档解析质量与解码吞吐，但修订后的 benchmark 分数不可与原榜单混比。 |
| [2611.37751](https://arxiv.org/abs/2611.37751) | 2026-11-28 | quantization | RTAQ: Reasoning Termination Aware Quantization for Mixture of Experts Architectures | 保护约 2% 的推理终止专家，并结合非均匀码本、背包分配和固定码本 OBS，在约 2 bit 下显著缓解长推理“无法停止”的崩溃。 |
| [2611.37799](https://arxiv.org/abs/2611.37799) | 2026-11-28 | knowledge_distillation | Beyond Decoupled Control: Rethinking Whole-Body Navigation for Humanoid Robots | HumiAct 蒸馏动作条件的当前/未来视觉特征并删除全部训练期教师模块，direct navigation SR 从 66.7% 提至 86.7%。 |
| [2611.37828](https://arxiv.org/abs/2611.37828) | 2026-11-28 | knowledge_distillation | Explanation-Guided Distillation for Human-Aligned LLM-Judges | Exp-Eval 用结构化解释 SFT+RLHF 训练轻量评分器，在多领域提高人类评分相关性，但在线集成仍可能调用教师和 10% 人工标签。 |
| [2611.37838](https://arxiv.org/abs/2611.37838) | 2026-11-28 | other | GeoGroup: Scalable Geometry-Preserving Dictionary Sharing for LLM Compression | 任意大小投影组共享稀疏字典，同时用矩阵免费 PCG 保留各自激活几何，在 40% 名义压缩下显著超过 GeoPair。 |
| [2611.37870](https://arxiv.org/abs/2611.37870) | 2026-11-28 | other | Parvulus: A 10M-Scale World Action Model for Robot Manipulation | 29M 世界建模辅助头仅用于训练，部署保留 9.9M 策略，LIBERO 达 90.88%±0.37%，C++/CUDA 延迟 7.79 ms。 |
| [2611.37899](https://arxiv.org/abs/2611.37899) | 2026-11-28 | knowledge_distillation | Generative Ising Models on a Quantum Annealer | 将 323 万参数 HyperIsing 教师蒸馏为 6,362 系数固定二次学生，QPU 微调有效但跨 SQA 采样器会退化。 |
| [2611.37909](https://arxiv.org/abs/2611.37909) | 2026-11-28 | knowledge_distillation | Pisco Sour: Blending Distillation and Demonstrations for End-to-End Driving | 在学生闭环状态上展开特权 RL 教师，并混入人类示范，将 TransFuser/FlashDrive 的每次违规行驶距离提至约 3.1/5.6 km。 |
| [2611.37942](https://arxiv.org/abs/2611.37942) | 2026-11-28 | other | PocketRL: Training a 7B Language Model with Reinforcement Learning on One RTX 5090 | 激活拟合低秩优化器与 BF16+4-bit 舍入余数使 7B RLVR 持久内存降低 84%，并在两个规模上超过 Dense 数学均值。 |
| [2611.37952](https://arxiv.org/abs/2611.37952) | 2026-11-28 | pruning | Native Position Reindexing for Sparse Attention | RiRoPE 在训练和推理中把每个 query 的选中 token 连续重编号，64K RULER 提升 6.14 点，并改善 512K 外推。 |

## 4. 四维评分（1–10）

评分是面向论文证据的编辑判断，不是跨任务统一 benchmark：**精度效果**衡量相对 dense/强基线的保持或提升；**压缩倍率**按各文实际对象评估权重、内存、FLOPs、步数或时延，不能直接等同；**创新性**衡量核心机制的新颖性；**可复现性**综合算法细节、数据、代码、硬件与本次实际验证。

| ID | 精度效果 | 压缩倍率 | 创新性 | 可复现性 | 主要评分依据 |
|---|---:|---:|---:|---:|---|
| 2611.37705 | 8 | 7 | 8 | 8 | 17/20 配置归一化质量损失≤1%，41% FLOPs 节省；覆盖 5 个奖励模型、20 配置且有 zero-calibration 版本。 |
| 2611.37710 | 8 | 8 | 9 | 6 | 八设置 LPIPS/SSIM 一致改善、1.33–2.62×；双时间线新颖，但每模型/后端/K 单独做昂贵策略训练。 |
| 2611.37711 | 9 | 9 | 9 | 5 | 4 步相对 50 步教师约 45×，HPSv3 更高；GN 跨潜空间更新有创新性，但 16B/33B、GB200 和专用引擎门槛高。 |
| 2611.37727 | 9 | 8 | 8 | 6 | pooled score 95.8、MTP 服务吞吐 1.5×；减层增宽与结构输出协同，但自建/修订 ground truth 限制外部复核。 |
| 2611.37751 | 9 | 9 | 9 | 8 | 两个 Qwen MoE 保留 BF16 平均准确率的 97.7%，routed-expert 显存 6.3×；机制清晰且本次完成 7 项本地测试，但未复测大 MoE。 |
| 2611.37799 | 8 | 5 | 8 | 5 | direct SR +20 点、五类扰动均值提升；教师零推理开销但无模型体积缩减，机器人数据、规划器和 15 路线限制复现。 |
| 2611.37828 | 8 | 7 | 8 | 6 | 多个相关性指标超过大 judge，2B–9B 学生具备成本优势；需任务标签、双 LoRA 和 RLHF，部分设置持续调用教师。 |
| 2611.37838 | 9 | 7 | 8 | 8 | 40% 名义压缩保留 95.5%/97.7% 七任务准确率；training-free、附录细节充分，实际求解仍需校准与 PCG 实现。 |
| 2611.37870 | 8 | 9 | 8 | 7 | 9.9M/约 20 MB、7.79 ms，标准 LIBERO 强；OOD 并非全面胜出，最优时延依赖专用引擎。 |
| 2611.37899 | 7 | 8 | 9 | 4 | 系数量约 1/508，QPU 条件准确率 64.39→85.08%；采样器依赖明显，且需量子硬件与 1,071 物理量子位嵌入。 |
| 2611.37909 | 9 | 6 | 8 | 4 | 两种学生闭环指标大幅提升，学生环境交互约少 700×；不压缩推理权重，且教师 1B 步、私有式传感器仿真成本高。 |
| 2611.37942 | 9 | 9 | 9 | 8 | 7B 持久内存 113→18 GiB，1.5B/7B 六集均值均高于 Dense；公式和消融完整，美元成本依赖租赁价格。 |
| 2611.37952 | 9 | 8 | 9 | 7 | 64K RULER +6.14、512K 保持约 90% 的 64K 分数；位置与稀疏训练协同新颖，仍需 continued pretraining 和专用 fused kernel。 |
| **平均值** | **8.46** | **7.69** | **8.46** | **6.31** | 仅用于本批内编辑性总结，不构成跨领域严格排行榜。 |

## 5. 整体分析

### 5.1 精度保持：从平均误差转向功能关键单元

RTAQ 的突出贡献是把低比特失败分解为知识损伤与终止行为损伤，并用 closing-position 路由日志定位少数关键专家。RiRoPE 与双连续时间缓存也说明，压缩误差必须结合其使用方式评价：稀疏注意力的位置距离、缓存误差的积分步长都会改变最终影响。相比只最小化平均权值 MSE，这类“功能/轨迹感知”目标更能解释极端压缩下的实际失败。

### 5.2 压缩对象高度多样，不能只看 bits/weight

本批包含约 2-bit routed experts、跨层字典共享、深度方向早退、训练优化器状态、少步扩散、缓存调度、可拆除辅助头以及硬件固定能量表示。RTAQ 的 6.3× 显存、PocketRL 的 84% 持久训练内存、REE-BoN 的 41% FLOPs 和 SANA 的约 45× 生成加速分别属于不同口径。实际选型应同时记录权重、索引/仿射开销、校准成本、训练成本、内核支持和目标硬件。

### 5.3 训练期容量与部署期容量分离成为共同趋势

SANA、HumiAct、Parvulus、Pisco Sour 均允许训练期使用强教师或辅助结构，但部署时移除部分或全部额外路径。这种方式不直接减少学生权重，却能减少教师在线调用、生成步数或辅助解码开销。评价时必须说明教师是否仍参与推理；Exp-Eval 在线集成和 Pisco 的特权教师就不能被描述为完全脱离大模型/仿真监督。

### 5.4 可复现性仍是主要短板

本批平均可复现性仅 6.31。主要阻塞不是公式不足，而是大模型/大教师训练、专有或高成本仿真、QPU/GB200/RTX 5090 等硬件、修订数据与专用内核。建议后续复现优先提供小张量参考实现、固定校准集、路由日志格式、期望码本/分配输出和单元测试，再扩展全模型结果。

## 6. Quantization 专项复现：RTAQ

唯一归入 quantization 的新增论文为 **2611.37751**。复现位于：

- [README.md](../../../scripts/quantization/2611.37751/README.md)
- [demo.py](../../../scripts/quantization/2611.37751/demo.py)
- [rtaq.py](../../../scripts/quantization/2611.37751/rtaq.py)
- [test_rtaq.py](../../../scripts/quantization/2611.37751/test_rtaq.py)

实现包括 2048-bin 激活加权直方图、精确一维 DP、K=3 特殊三值码本与 K=4…8 交替优化、终止专家保护、Fisher/输出成本、Lagrangian 二分与离散余量贪心、固定码本 GPTQ/OBS、SwiGLU 双矩阵顺序校正、仿射 BF16 舍入和输出增益折叠。

**实际验证**：语法检查通过，7 项单元测试全部通过；6 专家合成 routed-MoE 中保护集合、平均位宽和码点网格均通过断言，聚合输出相对误差由 **0.164545 降至 0.146963**。

**真实限制**：当前托管 Python 缺少 `torch`，实际执行 Qwen 路径返回 `ModuleNotFoundError: No module named 'torch'`，故未完成 Qwen3-0.6B 权重下载与真实前向。代码已实现 `Qwen/Qwen3-0.6B` 加载、hook 校准、量化写回和第二次前向；但 Qwen3-0.6B 是稠密模型，兼容移植不能被宣称为复现 MoE 终止专家现象，也未声称实现论文 packed kernel 的加速。

## 7. 分析索引

| ID | 深度分析 |
|---|---|
| 2611.37705 | [tech_analysis.md](../../../papers/2026-11/pruning/2611.37705/tech_analysis.md) |
| 2611.37710 | [tech_analysis.md](../../../papers/2026-11/other/2611.37710/tech_analysis.md) |
| 2611.37711 | [tech_analysis.md](../../../papers/2026-11/knowledge_distillation/2611.37711/tech_analysis.md) |
| 2611.37727 | [tech_analysis.md](../../../papers/2026-11/knowledge_distillation/2611.37727/tech_analysis.md) |
| 2611.37751 | [tech_analysis.md](../../../papers/2026-11/quantization/2611.37751/tech_analysis.md) |
| 2611.37799 | [tech_analysis.md](../../../papers/2026-11/knowledge_distillation/2611.37799/tech_analysis.md) |
| 2611.37828 | [tech_analysis.md](../../../papers/2026-11/knowledge_distillation/2611.37828/tech_analysis.md) |
| 2611.37838 | [tech_analysis.md](../../../papers/2026-11/other/2611.37838/tech_analysis.md) |
| 2611.37870 | [tech_analysis.md](../../../papers/2026-11/other/2611.37870/tech_analysis.md) |
| 2611.37899 | [tech_analysis.md](../../../papers/2026-11/knowledge_distillation/2611.37899/tech_analysis.md) |
| 2611.37909 | [tech_analysis.md](../../../papers/2026-11/knowledge_distillation/2611.37909/tech_analysis.md) |
| 2611.37942 | [tech_analysis.md](../../../papers/2026-11/other/2611.37942/tech_analysis.md) |
| 2611.37952 | [tech_analysis.md](../../../papers/2026-11/pruning/2611.37952/tech_analysis.md) |
