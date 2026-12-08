# MicroHAR: Kernel-Aware Design for Efficient Human Activity Recognition on Resource-Constrained Microcontrollers

- **arXiv ID**: 2612.11125
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.LG（MCU 人体活动识别 / kernel 感知设计）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: MicroHAR：kernel 感知的 MCU 人体活动识别设计——用 CMSIS-NN kernel 成本模型替代 MAC 计数假设。
- **一句话总结**: nRF5340（Arm Cortex-M33）上 int8 CMSIS-NN kernel profiling 显示每 MAC 成本依赖 kernel 与层形状（MAC 计数假设不成立）；kernel 成本模型预测未见模型延迟中位误差 4.5%（MACs 为 46%）；16 数据集上 macro-F1 与最准基线 TinierHAR 持平（80.6 vs 80.3%），实测延迟 −6.26×、峰值 RAM −12×，且快 2.65×。

## 研究背景与动机 (Background & Motivation)

- MCU 级 HAR 设计通常假设成本∝MAC 数；但 int8 CMSIS-NN kernel 的实际代价随 kernel 类型与形状变化（im2col/重排/量化开销）。
- 动机：以 kernel 实测成本模型驱动架构搜索，而非 MAC 代理。

## 核心方法与创新点 (Methodology & Innovations)

1. **kernel 成本模型**: CMSIS-NN kernel 延迟预测，中位误差 4.5%（vs MACs 46%）。
2. **kernel 感知搜索**: 架构选择以 kernel 实测为准。
3. **MCUNet 式资源约束**: 峰值 RAM/延迟双约束。
4. **16 数据集验证**: 跨 HAR 数据集泛化。

## 实验设计与结果 (Experiments & Results)

- **预测**: 4.5% vs 46%（中位误差）。
- **精度**: macro-F1 80.6 vs TinierHAR 80.3（持平）。
- **效率**: 延迟 −6.26×、RAM −12×、速度 +2.65×。

## 局限性与未来展望 (Limitations & Future Work)

- 限于 Cortex-M33 + CMSIS-NN；其他 MCU（RISC-V、Ambiq）kernel 库待建模。
- 成本模型的跨 shape 外推（极宽/极窄层）未深挖。
- 与 NPU 共存场景（对照 10988 GE 复用）的分工未讨论。

## 学术启发 (Takeaways for My Research)

1. **"MAC 假设"在 MCU 级失效**（46% 误差）：代理指标随平台下沉而失真——压缩方法的成本模型必须在目标 kernel 库上校准，这对端侧量化（INT8 部署）是直接警示。
2. **4.5% 中位误差的 kernel 模型**让"延迟感知 NAS"在 MCU 上可行。
3. 精度持平下 −6.26× 延迟说明 kernel 感知设计的红利大于模型改进。
