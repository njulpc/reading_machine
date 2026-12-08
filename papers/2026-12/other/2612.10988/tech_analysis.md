# Repurposing Microcontroller Graphics Engines for Deep Learning Inference

- **arXiv ID**: 2612.10988
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.AR（MCU 图形引擎复用 / 深度学习推理）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 把 MCU 的图形引擎（Graphics Engine, GE，又称 Pixel Processing Pipeline/2.5D GPU）从"只为显示屏" repurposing 为深度学习推理加速器。
- **一句话总结**: 首个通过 MCU GE 绘制操作执行 DL 层的研究 + 开源编译器（生成 CPU-GE 执行计划）；八感知模型（音频/视觉/运动）上 1.16-1.47× 更快、1.17-1.30× 更省电、CPU 占用大降；智能眼镜案例：GE 准备相机帧补充片上 NPU，帧率 +5.2×、CPU 空闲 96%；常开人检测全流程（RA8P1）吞吐 +5.2×、MCU 能耗 −4.8×、CPU 忙时 6.5ms→0.05ms/帧；GE 绘制操作基于无符号 8-bit 颜色通道（饱和+固定舍入），需处理有符号权重与更宽中间和。

## 研究背景与动机 (Background & Motivation)

- MCU 常是唯处理单元或 always-on 处理器（应用处理器休眠）；GE 传统只服务显示（UI 绘制、相机帧缩放/色转）。
- 显示屏大部分时间是静态或关闭的：智能手表屏幕日常仅 2% 时间活跃——GE 算力闲置。
- 数值计算通过绘制操作的历史（桌面图形硬件 GPGPU 前身）；量化 DL 层需有符号权重与宽中间和，GE 的 8-bit 无符号通道是错配。

## 核心方法与创新点 (Methodology & Innovations)

1. **GE 绘制操作算子化**: DL 层映射为绘制操作序列。
2. **开源编译器**: 生成 CPU-GE 执行计划（图 2）。
3. **GE→NPU 喂数**: GE 做最终 8-bit 输入转换并直写 NPU 输入缓冲。
4. **数制适配**: 解决有符号权重/宽累加 vs 8-bit 无符号通道的错配。

## 实验设计与结果 (Experiments & Results)

- **八模型**: 1.16-1.47× 速度、1.17-1.30× 能效。
- **智能眼镜**: 帧率 +5.2×、CPU 空闲 96%。
- **人检测**: +5.2× 吞吐、−4.8× 能耗、CPU 6.5→0.05ms/帧。

## 局限性与未来展望 (Limitations & Future Work)

- GE 算子表达能力（无 8-bit 有符号、宽累加）限制可映射层类型。
- 限于所选 MCU（RA8P1 等），GE 架构差异（NXP/Espressif/ST/Ambiq）的可移植性待验。
- 与 NPU 的分工边界（哪些层给 GE）依赖启发式。

## 学术启发 (Takeaways for My Research)

1. **"闲置 IP 复用"是端侧压缩的新方向**: 与其加专用加速器，不如唤醒沉睡的 GE——算力盘点应包括"非 AI"硬件块。
2. **8-bit 通道错配**是量化部署的隐性约束：量化格式设计需考虑目标硬件的数值通路（无符号/饱和/舍入），硬件感知量化（HAQ）思想的极端案例。
3. CPU 忙时 6.5→0.05ms 说明数据搬运（帧准备）才是 always-on 场景的瓶颈，不是算术。
