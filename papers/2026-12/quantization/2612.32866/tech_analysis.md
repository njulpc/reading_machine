# ZipSRAdamW: Masterless 4-Bit AdamW via Emb32/LN32 Protection, Zero-Division Preconditioner-Space Stochastic Rounding, and Single-Pass Fused Triton Kernels

- **arXiv ID**: 2612.32866
- **提交日期**: 2026-12-20（v1，abs 页 Submission history，2026-12-20 13:15）
- **主分类**: Machine Learning (cs.LG)
- **分析日期**: 2026-12-23
- **分析级别**: 精读（quantization）
- **证据边界**: 本分析基于 arXiv 摘要与 abs 页信息撰写，未逐句核对全文；所引数字均来自摘要。

## 核心速览

- **研究主题**: 无 FP32 主权重副本的 4-bit AdamW：Emb32/LN32 保护 + 预条件空间随机舍入 + 单遍融合 Triton 内核，持久内存 3.10–3.70 B/p。
- **一句话总结**: 作者指出现有 4-bit AdamW 把优化器状态从 8.0 降到 1.00 或 0.51 B/p，却仍保留 4.0 B/p 的 FP32 主副本，持久内存卡在 4.51–5.52 B/p；ZipSRAdamW（v0.1.0，Triton v3.1，Schema v2）是纯 Python+Triton 优化器，在稠密 2D 块上删除 FP32 主副本、保留完整逐元素二阶矩，CUDA（SM75/SM80/SM120）与 ROCm 6.4 零 C++ 扩展；Emb32/LN32 把稀疏 embedding 与 1D 范数留 FP32、对 2D 权重施加无偏 BF16 随机舍入，持久存储 3.10–3.70 B/p（6.74B 时 3.10 B/p）；代数零除预条件空间 Dyn4 SR + L1 缓存码本 + Philox-7 RNG 在 10 万元素上 0 失配、0 寄存器溢出；RTX PRO 6000 上对 124M–3.48B 比融合 FP32 AdamW 快 1.65×–2.68×、比 torchao 4-bit 快 4.73×–14.3×（至 6.74B，融合 AdamW 96 GB OOM）；A100 上 1.43×/1.44×；零混淆 2×2 消融分离出 Cautious-2D 收益 -0.0732/-0.1259 nat；单种子 Qwen2.5-1.5B RLVR 检查 10.68 GiB 内 0 非有限值。

## 研究背景与动机 (Background & Motivation)

- 训练侧内存墙：4-bit AdamW 已把优化器状态从 8.0 B/p 压到 1.00/0.51 B/p，但 FP32 主权重副本（4.0 B/p）仍在，持久内存停在 4.51–5.52 B/p。
- 删主副本的风险：权重更新被舍入到 BF16 会引入偏差，需要无偏的随机舍入（SR）机制。
- 工程现状：多数量化优化器依赖 C++ 扩展，跨平台（CUDA/ROCm、不同 SM 代际）构建与部署成本高。
- 分解指标视角：哪些参数必须高精度（embedding、1D norm）与哪些可激进（2D 稠密权重）应有区别对待。

## 核心方法与创新点 (Methodology & Innovations)

1. **Emb32/LN32 保护**：稀疏 embedding 与 1D 范数保留 FP32，2D 权重用无偏 BF16 随机舍入——按张量结构差异化精度，持久存储 3.10–3.70 B/p。
2. **零除预条件空间 Dyn4 SR**：在预条件（二阶矩归一化）空间做随机舍入，代数上避免零除；L1 缓存码本 + Philox-7 随机数，10 万元素 0 失配、0 寄存器溢出。
3. **Cautious masking（dot-segment 2D-only）**：保护未绑定（untied）的 lm_head 层。
4. **单遍融合 Triton 内核**：纯 Python + Triton（v3.1），零 C++ 扩展，CUDA SM75/80/120 与 ROCm 6.4 全平台。
5. **显存自适应路径**：24 GB VRAM 下 3.48B 走 auto_bypass（17.80 GiB 保留）；6.74B 走 CPUOffloadZipSR + step-in-backward（8.07 GB pinned host）。

## 实验设计与结果 (Experiments & Results)

- 速度（RTX PRO 6000 Blackwell SM120）：124M–3.48B 比融合 FP32 AdamW 快 1.65×–2.68×；比 torchao 4-bit 快 4.73×–14.3×（至 6.74B，融合 FP32 AdamW 在 96 GB 上 OOM）；A100 SM80 上 1.43×（1.42B）/1.44×（3.48B）；ZipSR 比 torchao+Emb32 快 4.16×、比 nubank ZIP-SR 快 15.94×（774M）。
- 精度（零混淆 2×2 消融，SM120）：Cautious-2D 收益 -0.0732 nat（124M）与 -0.1259 nat（774M）。
- 稳定性：单种子 Qwen2.5-1.5B RLVR 检查，10.68 GiB 保留、0 非有限值。
- ROCm 端注记：legacy v2 胜融合 AdamW（1.365×/1.361×），OSS v3.1 测得 0.779×/0.825×（Wave64 Philox-7）——跨平台性能不一致被如实报告。

## 局限性与未来展望 (Limitations & Future Work)

- 精度证据以消融与单种子检查为主，缺少多种子、多任务的端到端训练质量对照（摘要层面）。
- ROCm 上的性能回退（0.78×–0.83×）说明 Philox-7 RNG 的 Wave64 实现仍是瓶颈。
- 删除 FP32 主副本的长期收敛行为（大模型、长训练）未充分验证。
- 未来方向：多平台 RNG 优化、8-bit 及以上配置、与 ZeRO/FSDP 的组合。

## 学术启发 (Takeaways for My Research)

1. **训练侧量化的下一个战场是主副本**：状态压缩到 1 B/p 后，4.0 B/p 的 FP32 主副本成为最大单一内存项——Emb32/LN32 的差异化精度是务实路线。
2. 预条件空间做 SR 的"零除代数"设计细节很关键：直接在权重空间舍入会引入偏差，预条件空间的无偏性有代数保证。
3. 纯 Triton 零 C++ 的工程路线显著降低维护成本，对研究原型特别友好。
4. 证据边界：基于摘要；Dyn4 的码本结构、消融完整表格与 RLVR 检查细节以全文和开源代码（v0.1.0）为准。
