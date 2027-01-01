# EntroMCU: A Hardware-Algorithm Vision for LLM Inference on Microcontrollers

- **arXiv ID**: 2612.50328
- **v1 提交日期**: 2026-12-31（cs.AR 主分类，交叉 cs.LG）
- **分析级别**: 精读（quantization）
- **证据边界**: 基于 arXiv 官方 HTML 全文（ vision 论文）；论文为愿景与初步设计，无完整端到端基准，本机复现聚焦三值 GEMM 内核与熵编码权重传输的数值验证，见 scripts/quantization/2612.50328。

## 核心速览

- **研究主题**: 把 100M–500M 级小 LLM（如 Gemma 3 270M）部署到 Cortex-M55 级裸机 MCU（1–2 MB SRAM、无外部 DRAM、单核顺序执行、10–100 mW）的三个具体研究方向。
- **一句话总结**: EntroMCU 提出三值 GEMM 内核 + 熵编码权重传输、KV 感知的 SRAM/HyperRAM/Flash 内存管理、以及 ExecuTorch 图改造三件套，使 Gemma 3 270M 级模型在 MCU 级硬件上的部署从"只有 <15M 参数 TinyStories 玩具模型"走向真实预训练模型。

## 研究背景与动机

- 现有 MCU-LLM 部署只在合成儿童故事数据训练的 <15M 参数模型上实现（如 Deeploy 在实验性 RISC-V MCU 上跑 2.5M 参数 TinyLlama 变体）；真实预训练模型受限于 SRAM 容量、自回归循环的大 KV cache 与每步全词表 LM-head matmul。
- MCU 约束：1–2 MB 片上 SRAM、无 DRAM、顺序单核、毫瓦级功耗。

## 核心方法与创新点

- **三值 GEMM + 熵编码权重传输**：权重三值化（{-1,0,+1}）使 matmul 变为加减法，权重流以熵编码形式传输/存储，解码即算。
- **KV 感知内存管理**：按 SRAM/HyperRAM/Flash 层级分配 KV cache 与权重，HyperRAM 作中间层扩展。
- **ExecuTorch 图改造**：为适配 MCU 内存布局所需的一系列计算图操作（子图切分、内存规划）。

## 实验设计与结果

- 论文为愿景与初步方向论文（vision paper），未给出完整端到端精度/延迟基准；核心定量主张是三个研究方向的可行性论证与组件级设计（详细数字在 HTML 全文中亦以设计目标为主）。证据边界：精读基于全文，但实验数字有限，评分时按"概念验证"对待。

## 局限性与未来展望

- 三大组件（三值内核、KV 分层、图改造）均未达到"在真实 Gemma 3 270M 上端到端跑通"的成熟度；精度损失、收敛行为与延迟数字缺失。
- 三值量化对预训练模型的 PTQ 退化程度未量化（通常需要 QAT 或接受较大精度损失）。
- 未来方向：组件原型、与 CMSIS-NN/ExecuTorch 上游集成、真实 MCU 板基准。

## 学术启发

- MCU 部署把"量化"推到极端（三值 + 熵编码），提示低比特研究的另一端是编码与内存层级管理，而非精度恢复技巧。
- 对 Qwen3-0.6B 级模型的启示：0.6B 模型三值化后约 0.2 bit/权重有效存储，配合熵编码可能进入 MCU 可承载范围——这是量化研究向端侧延伸的极端参考点。
