# Policy Forcing: Learning KV Cache Masking Policy for AR Video Generation

> arXiv: 2612.03240 ｜ v1: 2026-12-02 ｜ 主分类: cs.CV ｜ 证据边界: 基于摘要与 abs 页，未精读全文。

## 核心速览

- **研究主题**：自回归视频扩散中 KV cache 的"规则化保留"缺陷——已有 forcing 策略按固定规则保留历史 KV entry，无法区分有用历史与冲突历史，也不知道各 entry 的效用随去噪步与 prompt 变化。
- **一句话总结**：Policy Forcing 学习一个轻量策略，在每个去噪步对冻结生成器的注意力选择性 mask 缓存帧；把 cache masking 形式化为 MDP（在共享条件下的反事实比较提供逐步监督），分钟级视频的时间一致性与视觉质量提升；策略可零重训迁移到其他生成器，并可与任务专用策略组合做多 prompt 生成。

## 研究背景与动机 (Background & Motivation)

自回归视频扩散靠保留历史 KV cache 对抗漂移（drift）。已有 forcing 策略的问题：规则化保留（rule-based retention）会（1）限制动态场景演化；（2）引入视觉伪影；（3）在 prompt 切换时传播错误。根源是规则不区分"有用历史"与"冲突历史"，也不建模各 cache entry 的效用随去噪步、prompt 变化的事实。关键挑战：每个 cache entry 的效用**依赖其他 entry 是否保留**——视频级单一 reward 无法给单个 masking 决策提供监督。

## 核心方法与创新点 (Methodology & Innovations)

1. **轻量 masking 策略**：在每去噪步决定 mask 哪些缓存帧（不微调冻结生成器本身），参数轻量。
2. **MDP 形式化 + 反事实比较**：cache masking 形式化为马尔可夫决策过程——在**共享条件**下做反事实比较（同样上下文、不同 mask 决策）逐步构造监督，绕开"entry 效用相互依赖"的监督难题。
3. **跨生成器零重训迁移**：学到的策略可直接用于其他生成器——策略学的是"何时屏蔽历史"的通用规律，不是某个模型的特例。
4. **策略组合**：与任务专用策略组合支持多 prompt 生成——模块化扩展。

## 实验设计与结果 (Experiments & Results)

- **设置**：自回归视频生成；指标为时间一致性、视觉质量（分钟级长视频）。
- **关键数字**：摘要未给出定量表格数字（定性结论：改善时间一致性与视觉质量、可迁移、可组合）；需全文补充。

## 局限性与未来展望 (Limitations & Future Work)

- 策略学习需要训练（虽有免训练部署，但策略本身训练的成本/数据未报告）。
- MDP 监督来自反事实比较——需要多次前向评估不同 mask 决策，训练期算力开销未量化。
- 只验证视频生成场景；文本 LLM 的 KV cache masking（长上下文漂移问题）是否适用未验证——但思想高度相关。

## 学术启发 (Takeaways for My Research)

1. **"entry 效用相互依赖 → 反事实 MDP 监督"**是解决组合决策 credit assignment 问题的干净方案——对 KV cache 压缩（量化/驱逐联合决策）有 directly 借鉴意义：量化误差同样相互依赖。
2. **学到的 masking 策略可跨模型迁移**提示：压缩策略（pruning/quantization policy）也可以做成"通用策略"蒸馏——学一次，部署多处。
3. "缓存错误在 prompt 切换时传播"的发现与 04959（middle KV 误差传播）互相印证：长程生成的 cache 管理是一阶问题而非工程细节。
