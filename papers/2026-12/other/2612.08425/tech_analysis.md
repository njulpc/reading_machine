# hls4ml-trainable: generating on-chip training hardware from Keras models with hls4ml

- **arXiv ID**: 2612.08425
- **提交日期**: 2026-12-04（v1，abs 页 Submission history；错过 2026-12-04 周五截止，随 2026-12-08 公告组首次出现，此前历史日更分支均未覆盖）
- **主分类**: cs.AR（FPGA 片上训练 / 量化训练硬件）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: hls4ml-trainable——从同一 Keras 模型与配置生成完整训练硬件（反向传播、损失梯度、优化器更新）的 HLS 扩展。
- **一句话总结**: hls4ml-trainable 覆盖 dense/卷积（含转置）/depthwise/separable/pooling/normalization/merge/attention/embedding/recurrent 层、16 激活、11 损失、6 优化器；QKeras 与 HGQ2 量化层按原库语义训练；生成 C++ 与 Keras 同样本训练权重一致（17,475 与 67,715 参数 transformer、4,899 参数 CNN 两 batch，误差 <4×10⁻⁵）；531,459 参数 transformer（4 block×128 token）编译 479s、宿主机 C 仿真约 77s/样本；Vitis HLS 2024.1 对三个小设计 C 综合（5ns 目标，AMD xczu7ev）：CNN 训练步在 reuse factor 1 下占 25% LUT、18% DSP，jet-tagging MLP 超 DSP 容量（255%）。

## 研究背景与动机 (Background & Motivation)

- FPGA 以纳秒-微秒延迟运行神经网络（粒子物理触发、控制系统、科学仪器），hls4ml 已使这成为常规操作。
- 立场论文呼吁"原地学习"的 FPGA（量子控制、等离子体控制、自适应光学、加速器调谐、自调谐仪器），设备端学习是趋势。
- 此前 FPGA 训练硬件要么手工定制、要么全数量统一定点格式——缺乏从 Keras 模型直接生成训练硬件的工具链。

## 核心方法与创新点 (Methodology & Innovations)

1. **同配置双生成**: 同一 Keras 模型+配置同时生成推理与训练（train_step 顶层函数：前向+保存反向所需+梯度+更新）。
2. **层/损失/优化器覆盖**: dense、卷积（转置）、depthwise、separable、pooling、normalization、merge、attention、embedding、recurrent；16 激活、11 损失、6 优化器。
3. **量化训练语义保持**: QKeras/HGQ2 量化层按其库语义训练（qkeras-v3 1.2.3、HGQ2 0.2.0 逐步对比）。
4. **极小改动侵入**: 仅改 hls4ml 四个文件（README、打包、citation、SeparableConv2D 单行修复）。

## 实验设计与结果 (Experiments & Results)

- **数值一致**: 17,475/67,715 参数 transformer 与 4,899 参数 CNN，训练两 batch 四样本，权重与 Keras 误差 <4×10⁻⁵。
- **成本**: 531,459 参数 transformer 编译 479s、77s/样本（宿主机 C 仿真）。
- **资源**: CNN 训练步（reuse factor 1）25% LUT、18% DSP；jet MLP 255% DSP（放不下）。

## 局限性与未来展望 (Limitations & Future Work)

- 宿主机 C 仿真 77s/样本 离片上实时训练差距大，需进一步综合与实现后端。
- jet MLP 的 DSP 超限说明乘法密集型层是资源瓶颈，需自动量化/复用调优。
- 仅 C 综合（未过实现阶段），时序与板上功耗未测。

## 学术启发 (Takeaways for My Research)

1. **"训练硬件生成"补全了模型压缩工具链的最后一环**: 从训练到部署再到原地再训练，hls4ml-trainable 使 FPGA 持续学习成为可能——对边缘自适应量化（on-device QAT）是基础设施级贡献。
2. **量化层训练语义严格对齐原库**（QKeras/HGQ2）是可信硬件量化的关键工程细节。
3. DSP 资源数据（18% vs 255%）提示 depthwise/separable 结构在训练硬件上的资源效率优势。
