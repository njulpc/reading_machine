# SPT1 (arXiv:2612.13263) 复现说明

## 论文
VoxNexus-MT-0.6B: A 631M-Parameter Multilingual Translation Model with SPT1 Sparse-Pair Ternary Quantization（v1 提交 2026-12-08）

## 复现内容
Qwen3-0.6B 的 MLP 投影（up/gate/down）上做 SPT1 式三值配对稀疏量化：
1. 阈值三值化 {-s, 0, +s}（目标约 50% 零）；
2. 配对约束：相邻权重对至多一个非零（1 bit 位置 + 1 bit 符号共享，平均每权重 1 bit + 少量 scale/bitmap 开销）；
3. 与 BF16、Q4 式 INT4 对比：有效 bit/weight、解析体积、困惑度变化。

## 运行
```bash
/usr/bin/python3 demo.py
```
CPU，约 5–10 分钟（两次模型加载 + 量化 + 困惑度评估）。

## 与论文的差异（诚实声明）
- 论文 SPT1 经 QAT 训练并配专用端侧 SDK（实测手机 115.49 tok/s）；本 demo 为 PTQ 版，未做 QAT，困惑度退化大于论文生产模型；
- 配对编码为结构近似（每对至多一个非零 + 共享符号 scale），论文的精确码流格式（1.016 bit 实测）未逐位复现；
- 无手机端速度/内存实测（无设备）；体积为解析估算；
- 论文指标为 33 语 1056 方向翻译 BLEU/COMET，本 demo 用英文文本困惑度代理质量。

## 结论
配对三值编码可真实执行（每对至多一个非零通过单元验证）、零比例 50.0%、有效约 1.03 bit/weight、MLP 体积解析对比 504→142（Q4 g128）→32 MiB（SPT1）。PTQ（无 QAT）下 SPT1 困惑度从 34.5 恶化到约 1.0e7，说明该编码必须与论文的 QAT 联合训练才可用——本 demo 诚实报告 PTQ 边界，数值见 run.log。
