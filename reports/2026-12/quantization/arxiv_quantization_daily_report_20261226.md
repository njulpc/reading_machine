# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-26
- **运行日（R）**: 2026-12-27（本地时区 Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-24 ~ 2026-12-26（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入，公告日期不作依据）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-27

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 75 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1297 个 |
| 本次三天窗口 v1 候选总数 | 571 篇（12-24: 489 / 12-25: 82 / 12-26: 0） |
| 窗口内语义相关（关键词预筛+人工复核后） | 130 篇（均为 12-24/12-25 v1；12-24 为主） |
| 窗口内与历史重复的 ID（已排除） | 40 个（12-24: 37 / 12-25: 3） |
| 排除历史重复后进入语义复核 | 90 篇（全部经人工复核，其中 90 篇与昨日复核结论一致即复用 DROP；438 篇零命中/新候选逐条复核） |
| 本次新增分析 | 7 篇（全部 v1=2026-12-24） |
| 新增 ID 与历史集合交集 | 0（空，已程序化校验） |

重复 ID 主要来自昨日分支（feature/arxiv-daily-2026-12-26，窗口 12-23~12-25）已分析集合，与"历史去重只认 tech_analysis.md 真实存在"的规则一致。

**关于 R-1=2026-12-26（周六）**：截至运行时，arXiv 五个分类的 /new 页最新公告日均为 2026-12-25（周六无公告，属正常覆盖形态而非抓取失败）；v1=12-26 的提交将在周一（12-28）公告后被下一轮三天窗口（12-26~12-28）自动回查。因此本日报准确区分：**12-26 当日"公开可检出相关论文"为 0（周末覆盖限制），非检索遗漏**。

## 二、逐日分布与分类

- 新增按 v1 提交日：2026-12-24 → 7 篇；2026-12-25 → 0 篇；2026-12-26 → 0 篇
- 按类别：量化 0 篇；剪枝 0 篇；蒸馏 0 篇；其他 7 篇
- 按分析级别：六节精读 0 篇；三节基础分析 7 篇
- **本窗口无量化论文**：故无深度精读与代码复现，7 篇全部为 other 类基础分析。

## 三、论文总表（7 篇新增）

| arXiv ID | 标题 | 类别 | 级别 | v1 日期 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|
| 2612.39699 | Compact Spatiotemporal Representations via Summary Tokens for Human Intracranial Recordings | 其他 | 基础分析 | 2026-12-24 | 7 | 7 | 7 | 5 |
| 2612.40183 | LiveDraft: Speculative Revision for Streaming Vision-Language Inference | 其他 | 基础分析 | 2026-12-24 | 8 | 6 | 8 | 6 |
| 2612.40687 | Compact and Unified Feed-Forward 4D Gaussian Splatting | 其他 | 基础分析 | 2026-12-24 | 8 | 9 | 8 | 4 |
| 2612.40857 | Adaptive Multi-Primitive Splatting for 3D Scene Reconstruction | 其他 | 基础分析 | 2026-12-24 | 7 | 7 | 8 | 4 |
| 2612.40952 | Omega Tide on Tranquillitatis II: Digit Recall Across 4,096 Tokens with 512 Bytes of State | 其他 | 基础分析 | 2026-12-24 | 6 | 9 | 7 | 5 |
| 2612.41130 | FORA: Allocating Gaussians Across Time for Feed-Forward Driving Scene Reconstruction | 其他 | 基础分析 | 2026-12-24 | 8 | 7 | 8 | 5 |
| 2612.40488 | DeCache: Decoupled and Damped Memory Purification for Robust Streaming Video Enhancement | 其他 | 基础分析 | 2026-12-24 | 8 | 7 | 8 | 4 |

评分（1-10）依据见第五节；分析全文见 papers/2026-12/other/<arxiv_id>/tech_analysis.md。

## 四、新增论文一句话结论（7 篇基础分析）

- **2612.39699** Compact Spatiotemporal Representations via Summary Tokens for Human Intracranial Recordings：iEEG 基础模型的时空摘要 token：信息瓶颈强迫重构经过时间/空间摘要表示，跨多数据集多任务超过已有 iEEG 基础模型
- **2612.40183** LiveDraft: Speculative Revision for Streaming Vision-Language Inference：LiveDraft：流式 VLM 的投机式修正，verify-then-revise 免训练加速 2.7-4.4×、GUI agent 推理 −48~56%
- **2612.40687** Compact and Unified Feed-Forward 4D Gaussian Splatting：紧凑前馈 4DGS：借视频压缩"预测-修正"复用高斯，比 NoPo4D 少 93-95% 高斯且 PSNR 更高
- **2612.40857** Adaptive Multi-Primitive Splatting for 3D Scene Reconstruction：AMPS：高斯/Beta/三角形异构原语按局部代价自适应路由，更少原语达 SOTA——容量效率机制
- **2612.40952** Omega Tide on Tranquillitatis II: Digit Recall Across 4,096 Tokens with 512 Bytes of State：512 字节状态 4096 token 后数字回忆 120/120，但 LAMBADA 开放续写 27/3849——极端状态压缩下检索与生成能力不对称
- **2612.41130** FORA: Allocating Gaussians Across Time for Feed-Forward Driving Scene Reconstruction：FORA：驾驶场景前景高斯预算按时序边际效用分配，Waymo 重建 +0.80~3.57 dB、nuScenes 插值 +4.41 dB
- **2612.40488** DeCache: Decoupled and Damped Memory Purification for Robust Streaming Video Enhancement：DeCache：流式 VSR 的 KV 缓存读写解耦防污染，在线/离线同因果不动点有证明，感知质量 SOTA

## 五、评分依据

- **2612.39699**（跨多数据集多任务超过已有 iEEG 基础模型（精度7）；摘要 token 表示压缩（压缩7）；时空双摘要+信息瓶颈（创新7）；标准 MAE 管线（复现5））
- **2612.40183**（加速同时准确率/完整性/流畅性反升（精度8）；投机修订省重复解码（压缩6）；verify-then-revise 流式化自投机（创新8）；免训练即插即用、代码开源（复现6））
- **2612.40687**（更少高斯数下 PSNR 更高（精度8）；高斯数 −93~95%（压缩9）；视频压缩预测-修正迁移到 4DGS（创新8）；前馈管线较复杂（复现4））
- **2612.40857**（更少原语匹配/超过 SOTA（精度7）；原语表示成本自适应（压缩7）；异构原语路由=容量效率机制（创新8）；统一光栅器工程重（复现4））
- **2612.40952**（精确回忆 120/120 但开放续写崩（精度6）；512 字节状态=极端压缩（压缩9）；检索-生成能力不对称的罕见实证（创新7）；评测笔记无方法（复现5））
- **2612.41130**（4 个前馈模型一致 +0.80~3.57 dB（精度8）；时序共享高斯预算（压缩7）；边际效用投放+消融充分（创新8）；消融设计干净可局部验（复现5））
- **2612.40488**（感知 SOTA、保真有竞争力（精度8）；因果 KV 缓存防污染（压缩7）；读写解耦不动点理论（创新8）；流式 VSR 专用管线（复现4））

## 六、量化复现

本窗口（v1 2026-12-24~26）经历史去重后**无 quantization 类新增论文**，按流水线规则不生成复现；scripts/quantization 无本次复现目录（亦未带入任何历史复现）。昨日分支的 8 个量化复现仍可在 feature/arxiv-daily-2026-12-26 的 scripts/quantization/ 下获取。

## 七、整体分析

**本窗口主题："表示预算的按代价分配"**。7 篇新增全部指向同一思想——表示/计算资源应按局部代价与边际效用分配，而非均匀铺开：FORA（41130）按预览误差与跨帧证据的边际效用投放高斯；AMPS（40857）按局部几何/外观把原语路由到异构类型；4DGS（40687）复用旧高斯、仅在误差处分配新的；DeCache（40488）区分"读用退化帧、写用伪干净帧"保护缓存；iEEG（39699）用信息瓶颈把重构压过双摘要 token；LiveDraft（40183）只对被反驳的草稿区间再生；Omega Tide（40952）则以极端对照（512 字节状态）展示了压缩预算花在不同能力上的不对称后果。这与前两日量化主线（"误差定位"→"结构感知分配"）一脉相承。

**精度效果**：FORA 的 +0.80~3.57 dB（4 个前馈模型一致）与 LiveDraft 的"加速且质量反升"是本窗口最稳的结果；Omega Tide 的 120/120 精确回忆 vs 27/3849 开放续写是罕见的负面对照，提示极端状态压缩应服务检索式而非生成式负载。

**压缩倍率**：4DGS 的高斯数 −93~95% 是本窗口最激进的表示压缩数字；Omega Tide 的 512 字节/流状态是系统级极端点。

**创新性**：DeCache 的"读写解耦不动点"（Gauss-Seidel/Jacobi 分析 + 在线/离线等价证明）是本窗口理论含量最高的工作；"视频压缩预测-修正迁移到 4DGS"与"投机解码迁移到流式 VLM 修订"是两个跨域借喻成功的例子。

**可复现性**：本窗口 7 篇均为基础分析（无量化论文，无复现义务）；LiveDraft 免训练且代码开源，复现门槛最低；4DGS/FORA/DeCache 需对应数据与管线，复现成本中等偏高。

## 八、检索证据（arXiv 官方 HTML 网页，未使用 API）

- 分类页扫描：cs.LG、cs.CL、cs.CV、cs.AI、cs.AR 的 /list/<cat>/new 与 /list/<cat>/recent（含 cross-lists 与分页），共 43 个列表页快照
- abs 页抓取：1519 篇成功、0 失败；v1 提交时间取自各 abs 页 Submission history
- 语义判定：关键词预筛 130 篇全部人工复核 + 441 篇零命中标题逐条复核（补录 7 篇）
- 归窗：窗口候选 571 篇（v1∈12-24/12-25/12-26），语义相关 130 篇，排除历史重复 40 篇后复核，最终新增 7 篇
- 12-26（周六）说明：五个分类 /new 页最新公告日均为 2026-12-25，周末无公告属正常形态；v1=12-26 提交将由下一轮窗口回查，不写成"检出零结果"
- 阳性对照：cs.AR recent 页可见 12-21/12-22 条目，确认分页已覆盖至窗口外相邻日期

## 九、证据链接

- 分析所引数字均来自各论文 arXiv 摘要与 abs 页（https://arxiv.org/abs/<id>）；基础分析未读全文处已在各 tech_analysis.md 标注证据边界。
- 历史去重集合来源：75 个远端 feature/arxiv-daily-* 分支 papers 树中的 tech_analysis.md。
