# GPU-Initiated CPU Expert Offload on Intel GPUs: Device-Side Hand-off Pitfalls and the Exposed CPU Step

- **arXiv ID**: 2612.10247
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.DC（MoE CPU 专家卸载 / GPU 发起通信）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: Intel GPU 上 GPU 发起的 CPU 专家卸载：把 CPU 当 rank 4、信箱（mailbox）握手、有界等待、graph capture，暴露并优化 CPU 步延迟。
- **一句话总结**: Qwen3-30B-A3B（128 专家选 8，路由专家占 61GB 中 58GB）单卡 24GB Arc Pro B60 上：原子加载丢 CPU 更新 76-84%、普通加载仅在同机其他进程用过设备时可见 host 写；完成字映射到设备内存后 2,132,000 次往返全正确且仅 +10μs/记录图；端到端：解码步并入单设备图，每 token 约 8ms 的 host 路径消失；空闲核轻 DRAM 流量 + 位精确任务细分把 CPU 步从 277μs 缩到 166μs/层；SGLang XPU 注意力下令牌 16.2-17.0ms vs host 编排桥 24.1-25.6ms（1.42-1.58×）；CPU 侧改动使 GSM8K 答案不变，XPU 注意力代价 0.8 点（95.2→94.4%）。

## 研究背景与动机 (Background & Motivation)

- MoE 每 token 激活少数专家但全部专家权重须驻留；混合 CPU-GPU 推理把注意力、路由、部分专家留 GPU，其余在宿主 CPU（大内存 + 新 Xeon 的 AMX）。
- 代价是每 MoE 层一次 CPU 往返，该模型每解码 token 48 次。
- 未解决的坑：kernel 等 host 写时的可见性（原子加载丢 76-84% 更新）、graph capture 下的往返、CPU 等待时 uncore 时钟从 2.2 降到 1.4 GHz（每 GPU 相位拖慢下一 CPU 步 30-40%）。

## 核心方法与创新点 (Methodology & Innovations)

1. **CPU 作 rank 4（4.1） + mailbox（4.2） + CPU proxy（4.3）**: 设备侧发起握手协议。
2. **有界等待（4.4）与 host 写可见性（4.5）**: 完成字放设备内存、主机映射；graph capture 兼容（4.6）。
3. **CPU 步优化**: 空闲核 DRAM 流量 + 位精确细分（277→166μs/层）。
4. **端到端单图**: 解码步录进单设备图，消除 8ms/token host 路径。

## 实验设计与结果 (Experiments & Results)

- **正确性**: 2,132,000 往返全对；GSM8K 答案不变。
- **速度**: 16.2-17.0ms/token vs 24.1-25.6ms（1.42-1.58×）。
- **代价**: XPU 注意力 −0.8 点。
- **微架构坑量化**: uncore 2.2→1.4GHz、CPU 步 +30-40% 拖慢。

## 局限性与未来展望 (Limitations & Future Work)

- 单卡 24GB 场景的特定配置，多卡/多 CPU 槽扩展未验。
- XPU 注意力 −0.8 点的精度代价在更强任务上的累积未知。
- mailbox 协议对其他 offload 场景（embedding 查表、采样）的可移植性待验证。

## 学术启发 (Takeaways for My Research)

1. **"设备侧发起 + 信箱握手"是卸载的正确抽象**: host 编排的每 token 8ms 路径被消除，说明控制面下沉到设备是卸载系统的关键优化。
2. **硬件可见性陷阱**（原子加载丢 76-84%）是低层系统论文的硬核贡献，评估任何卸载机制必须先做往返正确性压测。
3. uncore 时钟下垂提示：CPU-GPU 协同中的"等待即降频"会让 profiling 结果误导优化方向，须锁频对照。
