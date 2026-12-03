# AutoCache: 用智能体搜索自动发现 LLM 前缀缓存压缩算法

- **arXiv ID**: 2612.03651
- **标题**: AutoCache: Agentic Search for LLM Prefix Cache Compression
- **v1 提交日期**: 2026-12-02（cs.AI）
- **机构**: Cornell University / Meta（工作于 Meta 完成）/ National Yang Ming Chiao Tung University
- **代码**: 文中未给出公开代码链接

---

## 1. 核心速览

**研究主题**：用编码智能体（agentic program search）自动为 LLM 前缀缓存（prefix cache）搜索/设计压缩-重建程序。

**一句话总结**：AutoCache 把"为指定模型+负载定制压缩算法"建模为智能体搜索问题，在 SGLang 前缀缓存路径内直接评估压缩率、精度与解压带宽，在 RULER 32K 上对 Qwen3.5-9B 达到 **291.1×** KV 压缩（最强人工基线 KVTC 仅 16.0×），并首次挖掘出混合架构循环状态的低秩结构，把全缓存整体压缩推到 **222.6×**。

---

## 2. 研究背景与动机 (Background & Motivation)

- **前缀缓存**让服务端复用共享前缀的计算状态、跳过 prefill，直接降低 TTFT；但上下文变长、可复用前缀变多后，有限缓存容量引发驱逐与重算。实测（SGLang HiCache 服务 Qwen3.5-9B 于 TraceLab 多轮编码智能体轨迹）：加 200 GB 主存只在前几轮有效，约第 5 轮历史不再装得下，命中率跌到接近零、TTFT 回到纯 GPU 水平；加到 360 GB 后命中率超 90%、TTFT 稳定在约 5 s（比另外两种设置低约 10 倍）。
- **混合架构让缓存异构化**：现代模型的缓存态 = 全注意力 KV + 滑动窗口 KV + 循环状态（GDN/Mamba2/KDA 等）。32K 上下文下，全注意力 KV 之外的态在 Qwen3.5-9B 中占 4.5%、在 Gemma-4-12B 中占 **38%**。
- **单一压缩器跨模型行为差异巨大**（图 2(c) 在保留约 95% RULER 精度的最高压缩率）：xKV 在 Qwen3.5-9B 排第二（8.0×）但在 Gemma-4-12B 垫底（2.0×，因 Gemma 本身跨层共享 KV，跨层冗余少）；KIVI 与 TurboQuant 的排名也会随模型翻转；KVTC（变换+自适应量化+熵编码）在三个模型上都是最强基线，但其压缩率从 Qwen 的 16.0×、Gemma 的 16.1× 掉到 Nemotron-3.5-L-30B 的 8.1×。
- 既有方法只压全注意力 KV，**循环状态基本无人触碰**；靠人工为每个模型×负载定制完整压缩配方不可扩展。

---

## 3. 核心方法与创新点 (Methodology & Innovations)

1. **搜索形式化**：$\phi^\star=\arg\max_\phi R(\phi)$ s.t. $\mathrm{Acc}(\phi)\ge A_{\min}$、$B(\phi)\ge B_{\min}$；$R$ 为压缩率（原始字节/存储字节，含全部重建元数据），$B$ 为解压带宽（原始字节/解压时间）。实验中 $B_{\min}=10$ GB/s。
2. **压缩设计脚手架（Compression Design Harness）**：候选压缩器只需实现 `compress()` / `decompress()` 两个接口；框架负责架构相关的状态抽取、存储与恢复，直接在 **SGLang 缓存管理器与前缀缓存路径**内评估——既有真实高吞吐推理环境，又能同时测量字节节省与精度。
3. **搜索控制器**：基于 Claude Code（Claude Opus 5 后端）的 proposer 会话，每轮迭代并行跑 3 个会话，每轮 20 次迭代，4 张 H100 做循环内精度评估；配额受限的开发评估（quota-limited development evaluation）防止 agent 过拟合评估器。
4. **搜索空间**：可改变缓存表示、组合压缩机制（量化、低秩、稀疏、变换、预测、熵编码）、跨层/跨状态组件专项化。
5. **案例解剖（Qwen3.5-9B RULER 压缩器，附录 A）**：agent 发现的六步配方——(1) 标准化；(2) 跨层拼接 K/V 并联合投影（joint low-rank factorization across layers/keys/values，先逐层中心化与缩放、并恢复 key-norm）；(3) 选秩与精度；(4) 跨 token 预测（利用投影表示中的 token 间冗余）；(5) 量化 + 熵编码（对预测残差）；(6) 高显著性 token 补丁（投影误差最大的 token 追加修正，且**不读 query** 即可选出）。
6. **循环状态低秩发现（架构特性）**：agent 首次系统挖掘出混合模型循环状态此前未被利用的**低秩结构**，可安全低秩压缩。

---

## 4. 实验设计与结果 (Experiments & Results)

**设置**：4 个混合模型——Qwen3.5-9B（GDN+GQA）、Nemotron-3.5-L-30B（Mamba2+GQA）、Ling-3.0-tiny（KDA+MLA）、Gemma-4-12B（SWA(GQA)+全局 MQA）；32K 上下文，RULER 与 MRCR 基准；基线为 KIVI、TurboQuant、KVTC、xKV。

**KV 压缩（保留约 95% 无压缩精度，图 4）**：

| 模型 | AutoCache | 最强基线(KVTC) |
|---|---|---|
| Qwen3.5-9B / RULER | **291.1×** | 16.0× |
| Nemotron-3.5-L-30B / RULER | **91.3×** | 8.1× |
| Ling-3.0-tiny、Gemma-4-12B | 较低（KV 已紧凑：MLA/跨层共享） | — |

**全缓存联合压缩（图 5）**：仅压 KV 时，Qwen3.5-9B 与 Ling-3.0-tiny 全缓存压缩率被循环状态卡死在 **19.0× / 10.2×**；联合压缩 KV+循环状态后分别达到 **222.6× / 63.2×**（精度相当）；Gemma-4-12B 加入滑动窗口 KV 压缩后达 **119.1×**。

**agent 利用了什么**：RULER 的重复 haystack 极易压缩，needle 作为离群点被高精度保护；Qwen 配方中跨层联合低秩、跨 token 预测、残差熵编码的组合"人工难以设计"。

**消融（4.4）**：定制组件（探针工具、评估桥、带宽门）对搜索效果有实质影响；解压带宽门（10 GB/s）约束保证了搜索结果的实用性。

---

## 5. 局限性与未来展望 (Limitations & Future Work)

1. 已紧凑的 KV 表示（MLA、跨层共享）压缩空间天然受限，Ling/Gemma 上收益小；
2. 搜索成本不低：Claude Opus 5 + 4×H100、每轮 20 迭代，结果有随机性，可复现性与搜索预算是实际部署门槛；
3. 精度目标设为"约 95% 无压缩精度"，更激进或更宽松目标下的行为未深入；
4. 依赖 SGLang 生态，换推理框架需重做 harness。

展望：agentic search 有望成为"按模型×负载自动产出压缩算法"的新范式；循环状态低秩结构值得在更多混合架构上系统验证。

---

## 6. 学术启发 (Takeaways for My Research)

1. **压缩算法设计的范式转移**：把"人工设计压缩器"变成"搜索空间 + 评估 harness + 智能体"，对 KV cache 之外的组件（循环状态、MoE 路由缓存等）同样适用。
2. **评估接口的设计是关键资产**：`compress()/decompress()` 两接口 + 真实推理路径内评估，让搜索可以直接优化真实指标（字节、TTFT、带宽）而非代理指标——做压缩研究时应优先搭这样的 harness。
3. **离群 token 免 query 保护**、**跨层联合低秩前先逐层标准化**、**残差+熵编码**等具体技巧可直接迁移到手工压缩器设计中。
4. **混合架构的循环状态是未被开采的压缩富矿**：未来 KV 压缩工作应把循环状态纳入统一账本（本文 19.0×→222.6× 的差距就是最硬证据）。
