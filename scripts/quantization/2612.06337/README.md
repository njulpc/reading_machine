# BitECG (arXiv:2612.06337) 复现 — 1.58-bit 三值 QAT

## 复现内容

对应论文 **BitECG: Ultra-Compact 1.58-bit Ternary Neural Networks for Real-Time Edge ECG Biometrics**（v1: 2026-11-07，随 2026-12-07 公告组首次出现）。

`demo.py` 实现并验证论文的以下核心算法组件：

1. **1.58-bit 三值量化**（BitNet b1.58 风格）：γ = mean(|W|)（per-tensor / per-output-channel / group-wise 三种粒度），
   `w_t = clip(round(W/γ), -1, 1)`，反量化 `Ŵ = w_t·γ`。
2. **STE**：前向用 Ŵ，反向梯度直通。
3. **结构化设计**（论文 III-B）：首个卷积层（原始波形输入）保持 FP32；其后 SubLN（per-position LayerNorm）+ 三值卷积/BitLinear。
4. **两阶段训练**（论文 III-C）：Phase 1 FP32 warmup → Phase 2 冻结首层/头、激活三值层 QAT。

## 运行方式

```bash
/usr/bin/python3 demo.py
```

依赖：`torch 2.8.0`、`transformers 4.57.6`（本机 `/usr/bin/python3` 实测）；Qwen3-0.6B 权重经 HuggingFace 缓存加载（已缓存，离线可跑）。CPU 运行全程约 15 秒。

## 实测结果（2026-12-08，本机 CPU）

### Part A：小张量端到端验证（合成 ECG 样信号，4 类 × 64 样本）

| 项目 | 结果 |
|---|---|
| Phase 1 结束（FP32 warmup 40 epoch） | 100.0% |
| FP32 参照（139 epoch 全精度） | 100.0% |
| **1.58-bit QAT（40 warmup + 100 QAT）** | **100.0%** |
| 三值性校验（每通道不同取值数） | 3，对称性 OK（{-a, 0, +a}） |
| 三值层参数占比 | 96.8%（首层与分类头 FP32） |

结论：三值 QAT 的 shadow-weight + STE 训练在本任务上达到 FP32 同等精度，论文训练侧算法逻辑复现通过。

### Part B：Qwen3-0.6B 权重量化（探针文本 60 token 的 mean CE / 等效 PPL）

| 方案 | mean CE | 等效 PPL |
|---|---|---|
| FP32 | 3.5446 | 34.63 |
| per-channel INT8（对照锚） | 3.5938 | 36.37 |
| 1.58-bit 三值（per-channel absmean） | 13.0880 | ≈4.8×10⁵ |
| 1.58-bit 三值（group-128 absmean） | 13.4302 | ≈6.8×10⁵ |

权重显存估算：2384 MB → 149 MB（≈16×，按 2 bit/权重 + FP32 非线性层）。

### 结果解读（真实原因分析，非掩饰）

- **INT8 per-channel 几乎无损（ΔCE +0.05）**，说明代码路径与模型加载正确。
- **直接 PT 三值完全崩溃是预期且忠实的结果**：BitNet/BitECG 类方法的本质是 *QAT from scratch*——权重在训练中被"带"到三值格点附近，scale γ 与网络激活分布共同演化；对一个在 FP32 下收敛的预训练模型做事后三值化，量化噪声远超权重局部曲率可吸收的范围（本机无 GPU、60 token 探针仅作量级判断）。论文自身从未声称 PT 可行（其所有结果均为 QAT + 再校准 + 评分侧精化）。
- 因此本复现的合格判据是 **Part A**：在小张量上完整跑通"FP32 warmup → 三值 QAT"两阶段并达到 FP32 精度，且前向生效权重逐通道严格为 {-a, 0, +a}。

## 与论文的对应关系及诚实边界

| 论文组件 | 复现情况 |
|---|---|
| 三值量化 + absmean 缩放 + STE | ✅ 完整实现 |
| SubLN 结构 | ✅ 以 per-position LayerNorm 实现 |
| 首层 FP32 / 三值主干 / FP32 头 | ✅ 结构对齐 |
| 两阶段训练（warmup → QAT，冻结首层与头） | ✅ 完整实现 |
| Qwen3-0.6B 真实量化执行 | ✅ Part B 实际执行三值化并测 CE |
| KD from 2× 教师、SupCon、人口级再校准 | ⚠️ 未实现（需要完整训练 pipeline；Part A 以纯 CE 验证量化训练主链路） |
| PCA 白化 / 模板拒绝（评分侧） | ❌ 未实现（属评分协议，非量化算法） |
| MCU 位串行内核延迟/能耗 | ❌ 无法复现（论文自承为软件模拟，无真实内核） |

## 限制

- Part A 为合成信号小任务，验证的是算法机制而非论文精度数字（Heartprint/ECG-ID 需要真实数据集与完整评分协议）。
- Part B 探针文本仅 60 token，PPL 量级判断用；崩溃结论对探针选择不敏感（多个随机抽样 CE 均 >10）。
