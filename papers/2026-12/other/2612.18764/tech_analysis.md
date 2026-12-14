# Algorithm-Architecture-Front-End Co-Design for Streaming KWS and Barge-In on Non-Cacheable-Memory IoT Microcontrollers

- **arXiv ID**: 2612.18764
- **提交日期**: 2026-12-12（v1，abs 页 Submission history）
- **主分类**: cs.SD（cs.AR 交叉）
- **分析日期**: 2026-12-15
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 无 NPU 的密封 IoT 微控制器上连续关键词检测（KWS）与全双工打断（barge-in）的算法-架构-前端协同设计。
- **一句话总结**: 一篇教科书级端侧语音压缩部署：蒸馏+QAT+SIMD 环形缓冲三层协同，把连续 KWS 塞进 22.74 KiB SRAM 还顺手做了全双工打断。

## 方法要点

1. 算法层：因果八帧 block-max 的二元 KL 蒸馏加负箝位，帧率 12.5→100 Hz、40K 多尺度时序卷积；INT8 量化感知训练（QAT），3.83 MMAC/s。
2. 架构层：位掩码环形缓冲配合 ARMv8-M INT8 SIMD，把全部 KWS 状态压进 SRAM（22.74 KiB）、权重放 XIP Flash，绕开不可缓存的外部 PSRAM 瓶颈。
3. 前端层：状态门控原始麦克风路由，把待机 KWS 与非线性回声消除、有界增益控制隔离，并支持每轮状态完全复位；在三块 ARM Cortex-M33 BK7258 板与 bit-exact QEMU 上评估。

## 关键结果与一句话评价

Google Speech Commands v2 官方 11K 上 94.27%，以 3.83 MMAC/s 领先重 5.43–21.02× 的因果基线；平衡 GSC-12 94.72%（−0.40pp）、0 dB 下 70.94%（−2.33pp）；1.0 FA/h/kw 下逐关键词误拒率 17.44%；QEMU 上 INT8 SIMD 指令数减 4.13 倍（3.13 cycles/MAC，CPI=1.2 时 0.50 ms/20 ms），354 名人类说话人实测 1.57 FA/h。

一句话评价：一篇教科书级端侧语音压缩部署：蒸馏+QAT+SIMD 环形缓冲三层协同，把连续 KWS 塞进 22.74 KiB SRAM 还顺手做了全双工打断。
