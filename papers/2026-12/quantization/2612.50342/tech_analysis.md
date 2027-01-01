# MXFP4-BP211: Zero-Overhead Progressive Bit-Plane Decomposition for Per-Request Precision Scaling on Unified-Memory Blackwell MoEs

- **arXiv ID**: 2612.50342
- **v1 提交日期**: 2026-12-31（cs.LG 主分类，交叉 cs.AR、cs.DC）
- **分析级别**: 精读（quantization）
- **证据边界**: 基于 arXiv 官方 HTML 全文分析；Blackwell 实测未复跑，本机小张量验证位平面分解与 SWAR 重构算法，见 scripts/quantization/2612.50342。

## 核心速览

- **研究主题**: 统一内存工作站上服务万亿参数 MoE（Kimi-K3.1-Pro，2.78T 总参/104B 激活）时的带宽-精度墙——超半数路由专家驻留主机内存并经 NVLink-C2C 流式传输。
- **一句话总结**: MXFP4-BP211 把原生 OCP E2M1 4-bit 权重转置为三个 64KiB 页与 128B 缓存行不相交的位平面（[hi2|mid1|fine1]），用 5 个 SWAR 逻辑运算直接重构进 Blackwell FP4 Tensor Core，以 0 额外 RAM/磁盘/CUDA 图实现每请求 2/3/4-bit 精度伸缩；实测熵审计排除无损 2–3 bpw 压缩（block-32 无损条件熵地板 3.6400 bpw），balanced（3.04 bpw）相对 L2 误差比独立 3-bit 低 7.3%，fast（2.04 bpw）在 GB300 C2C 上达 1.94 倍（理论上限 98%），真实 2.78T 服务冷 64K prefill 加速 64.9–81.0%。

## 研究背景与动机

- 万亿 MoE 上静态 4-bit MXFP4 保真（实测 KLD 0.00585）但每冷专家 16.67 MB；静态 2-bit 字节减半但 KLD 涨约 6 倍且永久丢失 4-bit 权重。
- 无损压缩不可行：96 个真实专家审计得 block-32 无损条件熵地板 3.6400 bpw（16 符号熵 3.759–3.769 bpw，符号不相关），排除 2–3 bpw 无损路线；双份存储又溢出主机 RAM（单 4-bit Grace 层已用约 346 GiB/494.5 GiB）。
- 既有渐进方案（Any-Precision、BitStack、Matryoshka）面向 INT 权重且靠 LUT/FP16 反量化，放弃 Blackwell 原生 FP4 Tensor Core（15 PFLOPS vs FP16 2.5 PFLOPS）。

## 核心方法与创新点

- **位平面布局**：E2M1 nibble n=[s,e1,e0,m0] + UE8M0 CSF 权重按位拆为 hi2（50%，[s,e1]）、mid1（25%，[e0]）、fine1（25%，[m0]）三个页/缓存行不相交平面，0 字节额外存储。
- **5 逻辑运算 SWAR 解包**：bal 模式（5 ops：两次位平面散布 + 1 位移 + 两次 OR）直接重构 8 个 E2M1；fast 模式 OR 0x22222222 强制 (e0,m0)=(1,0) 映射到 {±1,±4} 再乘 α_vm≈0.728 尺度；high 模式 6 ops 0-ULP 精确恢复原生 MXFP4。
- **零图开销运行时**：单 CUDA 图内每请求质量档切换（0 额外图/重捕获/分配）；warp 级混合 batch max 安全；0-ULP 4-bit HBM 晋升（热专家全平面重组成原生 4-bit）；21.03 倍更快的 32 线程 CPU 打包器。
- **实测锚点**：n=16 真实专家 48 矩阵质量评估；n=64 nibble 分层；GB300（SM103 tcgen05）与 RTX PRO 6000（SM120 mxf4 m16n8k64）双架构验证。

## 实验设计与结果

- **设置**：moonshotai/Kimi-K3.1-Pro（93 层、1.35 TiB MXFP4 专家）；双 DGX Station GB300 + RTX PRO 6000（TP=2 + EP=2）；973/973 请求 0 错误、1M KV。
- **核心数字**：balanced 相对 L2 误差 0.215648 vs 独立 3-bit p3-trick-vm 0.232577（−7.3%）且保持 0-ULP 4-bit 可恢复；fast C2C 1.94×（98.0% 线 cap）、PCIe Gen5 1.979×（99.9%）；纯 GDDR7 下 fast 比扁平 MXFP4 快 1.40–1.61×；冷 64K prefill balanced +64.9%（4,530±133 tok/s）、fast +81.0%（4,973±38，峰值 5,017）；冷 TTFT 2.07×；10 题推理/编码 0 重复 0 泄漏，fast E2E +16.1%。
- **质量-速度 Pareto**：解码 KLD（T=1）单调 0.0081→0.0106→0.0243（high→balanced→fast）；top-1 一致 95.83%（high Method B）。
- **反例**：C=1 冷散文解码反而 66.89→59.81 tok/s（未融合冷流启动开销 8–11 ms + 接受率敏感）。

## 局限性与未来展望

- 方法严格绑定 Blackwell（SM103/SM120）FP4 指令集与 OCP MXFP4 格式；Hopper/Ada 无原生 FP4 路径，需退回 FP16 MMA（6 倍峰值损失）。
- fast 模式 −0.0078 cosine 的诚实代价（相对无约束 2-bit 重优化）；逐行 FP16 质心只 +0.0013 cosine 但破坏 FP4 Tensor Core 执行。
- NVFP4（E4M3 group-16）扩展只是结构化论证，无实证。
- 未来方向：NVFP4 原生基准、 AttnRes 块边界冷专家 deferral 等运行时协同、把位平面思想推广到 KV/激活。

## 学术启发

- 本批次最重要的系统设计论文之一："渐进位平面 + 原生低精度算子"绕过了"无损压缩地板"与"静态精度承诺"两堵墙——熵审计先行（证明无损不可行）再设计有损渐进，方法论值得所有压缩工作效仿。
- 与 EchoQuant（读取预算）、WaveFit（波感知调度）并列，构成本窗口"按需精度"三件套：压缩的下一步是按请求/按步/按层动态决定精度，而非统一位宽。
