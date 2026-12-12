# Preserving Open-Vocabulary Semantics in Binary Head One-Stage Detectors (DASH/BiDASH)

- **arXiv ID**: 2612.16873
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.CV（开放词汇检测 / 二值神经网络头）
- **分析日期**: 2026-12-11
- **分析级别**: 精读（quantization）

## 核心速览

- **研究主题**: 开放词汇目标检测（OVOD）检测头的 1-bit 二值化：在 head 处理每个特征位置的前提下，保住新类别的 region-text 排序语义。
- **一句话总结**: BiDASH 用轻量交叉交互头（LCI-Head）替掉稠密卷积塔、用稠密语义对齐（DSA）把冻结 crop 语义对齐到 proposal 指定的稠密位置，使 1-bit 头在 OV-COCO（ViT-B/16）上取得 35.6 novel AP50（FP DASH 36.5、同档位 1-bit OV-FCOS 仅 32.1），保留全精度 97.64% 的精度，ARM 手机 bit-packed 头延迟 2125→556 ms（3.82×）。

## 研究背景与动机 (Background & Motivation)

- OVOD 面向边缘感知（机器人、移动端），二值化（XNOR+popcount）可大幅降低头开销；但 dense prediction 里 head 仍处理每个位置，量化会扰乱新类别识别所需的 region-text 排序。
- 受控观察：仅保留 pooled-proposal 余弦约束（CLIPSelf 式）时，1-bit 化把某新类别的 GT 排名从 3 拖到 12——pooled 监督与检测器的 location-wise readout 错位，是二值头掉点的根源。

## 核心方法与创新点 (Methodology & Innovations)

1. **LCI-Head（Lightweight Cross-Interaction Head）**：把 FCOS 式堆叠稠密卷积塔分解为局部空间混合 + 通道变换 + 全局上下文向量交互三部分，降低头算力同时保住 dense prediction 能力；单阶段范式无 proposal 选择/RoIAlign，天然适配 1-bit 权重激活。
2. **DSA（Dense Semantic Alignment）**：把每个 proposal 指定的位置拉向对应 crop 的冻结语义嵌入、推离过滤后的负样本 crop，同时保留 pooled-proposal 余弦约束——让蒸馏对齐检测器的位置级读出。
3. **受控研究协议**：冻结文本表示与特征金字塔、只变 head；匹配 FP/1-bit 对照、bit-aware 复杂度核算、ARM 实测 bit-packed 延迟——首个 1-bit OVOD 检测头系统化研究。

## 实验设计与结果 (Experiments & Results)

- **主结果**：OV-COCO（ViT-B/16）BiDASH 35.6 novel AP50 vs FP DASH 36.5、1-bit OV-FCOS 32.1；保留全精度 97.64%。
- **消融**：头二值化损失从 4.7 分（基线）→ 2.4 分（DSA）→ 0.9 分（LCI-Head + DSA）。
- **定性**：DSA 使被 1-bit 打掉的 GT 类别回到 Top-5，检测 IoU 0.70→0.79。
- **长尾与部署**：OV-LVIS 稀有类 box AP 19.9→16.6（头二值化后）；ARM 手机 bit-packed 头 2125→556 ms（3.82×）。

## 局限性与未来展望 (Limitations & Future Work)

- 稀有类（LVIS rare）仍有 3.3 个 AP 损失，二值化对长尾类别的排序语义损伤更重。
- 仅头二值化，骨干与文本编码器仍是全精度，端到端 bit-aware 账尚不完整。
- 1-bit 激活约束了特征表达上限；与量化感知训练（QAT）全模型二值化的衔接未探索。

## 学术启发 (Takeaways for My Research)

- **dense 任务里，监督粒度要对齐读出粒度**：pooled 监督在 dense prediction 下失效（GT rank 3→12），location-wise 稠密监督把二值化损失从 4.7 压到 0.9——这个原则适用于一切"池化监督 vs 稠密预测"的蒸馏场景。
- **受控消融是二值化研究的稀缺点**：固定骨干与文本塔、只动 head，配合 bit-aware 复杂度核算与 ARM 实测延迟，让"1-bit 头值多少"成为可回答的问题；我们的量化复现也应尽量采用这种单变量协议。
- **排序语义是比绝对精度更细的诊断**：top-5 recall、GT rank 变化比单一 AP 更早暴露量化对开放词汇能力的侵蚀。
