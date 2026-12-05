# arXiv 模型压缩日报 2026-12-05（运行日 2026-12-06）

- **检索窗口**：2026-12-03 ~ 2026-12-05（R-3 ~ R-1，本地时区）
- **数据源**：arXiv 官方 HTML 分类页（cs.LG / cs.CL / cs.CV / cs.AI / cs.AR 的 /list/<cat>/new 与 /list/<cat>/recent），未使用 arXiv API
- **生成时间**：2026-12-06（Asia/Shanghai）

## 一、覆盖证据与逐日结果

| 日期 | 是否已公告 | 覆盖证据 | 原始相关数 |
|---|---|---|---|
| 2026-12-03（周四） | 已公告 | Fri, 4 Dec 2026 组（arXiv 组标签日 = v1 提交日 + 1，已实证）。五个分类 /new 页分节提取数与页面声明 "showing N of N" 全部一致，且与 /recent 页当日条目总数逐一吻合：cs.LG 226、cs.CL 115、cs.CV 292、cs.AI 285、cs.AR 21，合计去重后 728 篇 v1=12-03 候选全量复核 | **33** |
| 2026-12-04（周五） | **未公告** | 截至运行时（周六）arXiv 官方网页未检出：五个分类 /new 页顶部组仍为 "Showing new listings for Friday, 4 December 2026"，无 Sat 5 Dec / Mon 7 Dec 组（v1=12-04 的论文预计进入 Mon, 7 Dec 组） | **0** |
| 2026-12-05（周六） | **未公告** | 同上，arXiv 周末无公告，v1=12-05 论文预计进入 Tue, 8 Dec 组 | **0** |

阳性对照：/recent 页可见窗口外相邻组（Thu, 3 Dec / Wed, 2 Dec 等），证明页面渲染与分页正常，零结果非抓取失败。12-04、12-05 两天靠后续运行的三天窗口自动回查。

## 二、去重审计

- **扫描历史分支数**：61 个远端 `origin/feature/arxiv-daily-*`
- **历史已分析 ID 数**：**823**（以各分支 papers//<arxiv_id>/tech_analysis.md 实际存在为准；其中含昨日分支 feature/arxiv-daily-2026-12-05 的 41 篇）
- **逐日原始相关数**：12-03 = 33；12-04 = 0；12-05 = 0（窗口相关总数 33）
- **历史重复 ID**：26 篇（全部来自昨日分支 2026-12-05 的 v1=12-03 组，例：2612.04850、2612.05140、2612.05557 等；已程序化核验 26 ⊆ 823）
- **窗口内新增 ID**：**7**（与历史 823 交集为空，程序化核验）
- **v1 日期纠偏**：3 篇在 12-03 公告组中出现但 v1 不在窗口内的论文被剔除——2612.04377（v1=11-26）、2612.04379（v1=11-27）、2612.04683（v1=12-02），归入其真实提交日所属窗口。

## 三、本次新增 7 篇总表（评分 1–10）

| arXiv ID | 标题 | 分类 | 实际提交日 | 精度效果 | 压缩倍率 | 创新性 | 可复现性 |
|---|---|---|---|---|---|---|---|
| 2612.04928 | MURL: Learning Memory Update Policies for Streaming Video Understanding through RL | pruning | 2026-12-03 | 7 | 8 | 8 | 6 |
| 2612.05508 | StreamViT-Prune: Causal Token Reduction Inside ViTs for Streaming Video-LLMs | pruning | 2026-12-03 | 8 | 7 | 7 | 8 |
| 2612.05825 | Fewer Messages or Coarser Messages? An Equal-Bit Comparison Between Recurrent Modules | quantization | 2026-12-03 | 6 | 8 | 8 | 8 |
| 2612.05230 | CLOSURE-VLA: Narrow Visual States for Efficient Robot Policies | other | 2026-12-03 | 8 | 6 | 8 | 6 |
| 2612.06276 | Not Every Token Deserves Softmax (Ark) | other | 2026-12-03 | 8 | 9 | 9 | 5 |
| 2612.06310 | Divide and Accelerate (DnA): Source-Target Asymmetry for Video Editing | other | 2026-12-03 | 7 | 7 | 7 | 7 |
| 2612.06314 | ScaleTok: How Should Latent Token Budgets Scale for DiTs | other | 2026-12-03 | 7 | 8 | 7 | 7 |

### 一句话结论（按分类）

**剪枝（2）**
- **2612.04928 MURL**：冻结 Qwen3.5-4B/9B 主干，用强化学习（奖励=压缩后 caption 交叉熵变化）训练带历史门控（历史分数+存活年龄）的流式视觉 token 保留策略，把"记忆会被反复再压缩"这一现实约束显式建模，同预算下优于启发式选择与 KV 剪枝基线。
- **2612.05508 StreamViT-Prune**：免训练、严格因果的 ViT 内部渐进 token 剪枝，注意力重要性×时间新颖性双信号加 EMA 平滑，10% 预算下 LLaVA-OneVision-7B 视觉 GFLOPs −23.5%、ViT 编码延迟 −18.4%，预算越紧优势越大（+0.2→+1.8）。

**量化（1）**
- **2612.05825**：1/16 载荷预算下把"均匀 2-bit""固定时刻 4-bit""4-bit 按变化发送（C4）"做等比特干净对比（预注册假设），C4 在 372/375、368/375 个模型上分别胜过两个对照，证明增益来自"何时发"而非"保留 4-bit"。

**其他（4）**
- **2612.05230 CLOSURE-VLA**：VLA 视觉端"原位窄状态"压缩（64 全宽 + 448×128 维），保留空间位置索引只压宽度，LIBERO 96.35% vs dense 96.95%、全策略 1.34× 加速，窄状态的信息保留优于直接删除（MAE 0.02236 vs 0.03551）。
- **2612.06276 Ark**：逐 token、逐层、逐 KV group 学习路由 softmax-KV-cache 与线性循环状态，内存约为 Transformer 的 1/10、比混合架构少 25–53%，64K 解码快 1.8–3.8×，是 KV 压缩架构化方向的强有力新范式。
- **2612.06310 DnA**：量化源/目标 token 计算不对称性（2.37–15.25×）并做角色感知的缓存与 token 缩减，免训练最高 10× FLOPs 加速仍保真。
- **2612.06314 ScaleTok**：latent token 预算可随图像面积**亚线性**增长——开方分配在 512×512 以一半 token 逼近线性分配保真度，DiT-XL 每步 FLOPs −53%。

## 四、量化复现（Qwen3-0.6B）

- **2612.05825** → `scripts/quantization/2612.05825/`（README.md + demo.py）
- 忠实实现三方案（uniform-2bit / fixed-time-4bit / send-on-change-4bit）+ 1/16 载荷记账 + 论文式 θ 校准与"均达预算"可比子集协议；以 block 间 hidden state 为"模块间消息"在第 14 层注入。
- **实跑结果（8 文本平均，CPU 约 32s）**：排序 C4(3.32) < F4(3.63) < U2(8.70)（KL），与论文方向一致；C4≤U2 为 8/8（论文 372/375）；C4 达预算率 3/8（θ 跨分布迁移上漂，与论文 155/530 未达预算同型，如实报告）。完整数字与差异分析见该目录 README。

## 五、整体观察

1. 本日窗口恰逢周末公告空窗，全部新增来自 12-03 组的**重新深扫**：7 篇中 5 篇（04928、05508、05825、06276、06314）是昨日运行因候选筛选边界未纳入的漏网之作，凸显"逐日全量语义复核"的必要性。
2. 主题热点：流式视频理解的 token/KV 保留策略（04928、05508）、KV 压缩的架构化学习路由（06276）、按功能/角色分层的异构压缩（05230、06310）、压缩预算的标度律（06314）。
3. 方法论亮点：05825 的"等比特对照 + 预注册假设"与 06276 的"自适应预算惩罚"值得在复现工作中沿用。
