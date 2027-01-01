# Rounding Errors and Bit Allocation in Mamba Language Models

- **arXiv ID**: 2612.50297
- **v1 提交日期**: 2026-12-31（cs.LG）
- **分析级别**: 精读（quantization）
- **证据边界**: 基于 arXiv 官方 HTML 全文分析；完整 GPTQ 管线未复现，本机小张量验证 Fisher 分组评分与位分配对比，见 scripts/quantization/2612.50297。

## 核心速览

- **研究主题**: Mamba 语言模型权重在约 2.85 bit/权重的激进预算下，"舍入误差如何分组计分"决定位分配质量——两个大舍入误差可在预测上互相抵消，逐权重独立计分看不见这种结构。
- **一句话总结**: 比较了 Fisher 计分中三种误差分组方式（Diagonal 逐权重、Row 按输出行、Block 按功能块），在 Mamba-1 上按行分组改善 next-token 预测、Mamba-2 2.7B 上顺序反转；恢复 gate/value 权重精度可回收 0.299 nats 损失中的 0.285；Hadamard 旋转后行分组重新占优；ARC-Easy 上两种分配准确率仅差 0.28 个百分点，却使六题之一的答案不同。

## 研究背景与动机

- 均匀低比特量化（GPTQ 类）之后，混合精度位分配（哪些 tile 给 2-bit、哪些给 3-bit）是 Mamba 模型的最后精度来源；Fisher 信息计分方式（误差分组粒度）影响分配但未被系统比较。
- Mamba 的序列混合器（mixer）投影具有功能分组结构（recurrence/gate/value），逐权重计分破坏这种结构。

## 核心方法与创新点

- **三种 Fisher 分组规则**：Diagonal（逐权重）、Row（按输出行）、Block（按功能块，如 recurrence 投影），在相同候选权重与相同文件大小下比较（G128 GPTQ 重建 + 序列化字节数一致）。
- **开销再投资分析**：FP16 存 scale（每 128 权重省 16 bit）不改 Row vs Diagonal 差异（<10⁻⁴ nats），把省下的字节再买权重码（2.850→2.975 mixer bits）使 Row 损失降 0.710 nats，超过所有分组差异。
- **旋转基对照**：原生基上 Mamba-2 2.7B 的 Row−Diagonal 差距 +0.221 nats，Hadamard 旋转后 −0.287 nats（FP32 scale）/−0.045（FP16 再投资）——旋转改变分组规则的相对排序。
- **gate/value 保护**：恢复 gate 与 value 权重精度可回收 0.285/0.299 nats；demotion 分析显示 82/112 个早期 demotion 在原生 FP32、240/323 在旋转后，全部位于早期层。

## 实验设计与结果

- **设置**：Mamba-1 1.4B/2.8B、Mamba-2 1.3B/2.7B；8 bank 校准/评测；WikiText-2/C4/ARC-Easy/HellaSwag；局部 GPTQ（H=XᵀX/8192 FP32）+ 512 梯度 Fisher。
- **核心数字**：2.85 mixer bits 下 Mamba-1 Row 优于 Diagonal，Mamba-2 2.7B 相反；最差十分位 token 占 WikiText-2 净损失增量的 130%、C4 的 296%；ARC-Easy 2,376 题中 3,146 对预测变化、净改善仅 54；解码 7.47 tok/s vs FP16 29.15 tok/s（3.5 whole-file bits，L40S）。
- **校准稳健性**：T 从 64→512 梯度时 Row/Block 的 4.4–12.8%/15.1–22.2% 权重变精度，秩相关 0.935+。

## 局限性与未来展望

- 结论对模型代际敏感（Mamba-1 vs Mamba-2 排序相反），无统一规则；Block 规则只在 G128 per-row scale 网格下稳定优于 Diagonal 0.043 nats（3.5 bits），4.0 bits 缩到 0.006。
- 只覆盖权重（mixer 与 FFN），未涉及状态量化；分组规则与激活量化的交互未测。
- 最差十分位 token 集中于窗口后部（46.6%）与低频类型，提示长上下文尾部需要更高精度，但论文未给出在线分配方案。
- 未来方向：按位置的动态位宽、分组规则与旋转的联合设计、把行分组推广到 delta-rule 层。

## 学术启发

- 核心警示：在低比特预算下"准确率几乎相同（0.28 pp）但六分之一题目答案不同"——平均指标再次掩盖逐条差异，与 49790 的护栏审计互为镜像。
- 实践建议：Mamba 混合精度应把 scale 存 FP16 并再投资字节（0.710 nats 收益大于一切分组技巧），这是低成本高回报的工程决策。
