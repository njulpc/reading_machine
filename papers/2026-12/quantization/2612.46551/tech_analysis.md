# SLIM-Q: Empirical Analysis of Tied-Embedding Compression, Vocabulary Pruning, and Asymmetric Quantization for Edge SLMs

- **arXiv ID**: 2612.46551
- **提交日期**: 2026-12-29（v1，abs 页 Submission history）
- **主分类**: Machine Learning (cs.LG)；交叉 cs.CL、cs.AR
- **分析日期**: 2026-12-31
- **分析级别**: 深度精读（quantization）
- **证据边界**: 本分析基于 arXiv 官方 HTML 全文，数字与设置引自正文表格（Table 1–4）。

## 核心速览

- **研究主题**: 0.8B–2B 级边缘小语言模型（SLM）在 Android 手机上的量化部署——为何极端低比特（TQ2_0/Q1_0）在 35B 级 MoE 上有效却在小模型上崩塌、巨型多语词表嵌入如何免重训裁剪、以及如何按"架构角色 × 硬件 kernel 可用性"做非对称混合精度。
- **一句话总结**: SLIM-Q 通过 ARM64 kernel 审计发现 Q2_K/TQ2_0 无 CPU_REPACK 内核造成的 decode/prefill 割裂，提出脚本域零反量化 BPE 闭包词表剪枝（248,320→182,528 token，−75.8 MiB，+0.0011 BPB 漂移、0/500 不一致项）与角色非对称混合量化（保护 full-attention/boundary/ffn_down，内部 DeltaNet/MoE gate-up 压到 Q2_K），在 Qwen3.5-2B 上实现 1020.7 MiB（−16.4%）@ 83.0% 准确率 +18.5% x86 解码吞吐，及 820.0 MiB（−32.9%）@ 80.0% +30.6% Pixel 7 Pro 解码加速，并给出"perplexity 与函数调用准确率脱敏"的重要实证（Q4_K_M BPB 接近 F16 但 BFCL 42.5% vs 70.5%）。

## 研究背景与动机

1. **移动端约束三重奏**: 1 GiB 内存背景任务上限、LPDDR5 带宽、CPU/GPU kernel 覆盖不均，使"均匀低比特" recipes 在 SLM 上失效——TQ2_0/Q1_0 在 0.8B–2B dense 与窄专家 MoE（Ling-3.0-tiny）上崩塌（40-case pilot 上 4 层 TQ2_0 使准确率 87.5%→35.0%，Q1_0→27.5%）。
2. **巨型 tied embedding 是移动端尺寸主项**: Qwen3.5-2B/0.8B 的 248,320-token 词表以 Q6_K 存储占模型 33%/39%（398/199 MiB），且每个生成 token 都要乘。
3. **均匀精度忽略两个维度**: 架构敏感度（Gated DeltaNet vs full attention；ffn_down 直连残差流远比 gate/up 敏感）与硬件 kernel 不对称（ARM64 CPU_REPACK 只覆盖 4-bit 及以上格式，Q2_K/TQ2_0 缺失，造成 decode 加速但 prefill −15~31% 的割裂）。

## 核心方法与创新点

1. **硬件 kernel 审计（实证基础）**: 审计 llama.cpp b12774 的 repack.cpp/quants.c/Metal 内核，系统整理 ARM64 CPU_REPACK（Q4_0/IQ4_NL/MXFP4/Q4_K/Q5_K/Q6_K/Q8_0/Q1_0 有、Q2_K/TQ2_0 无）、iOS Metal、ik_llama.cpp _R4/_R8 离线 repack 三张"kernel 可用性地图"。
2. **脚本域零反量化 BPE 闭包剪枝（核心算法贡献）**: 保留 256 个单字节 fallback token 与控制 token、全部单字符 CJK/ASCII token，按 token ID 升序贪心填充，对 BPE merge 父集做传递闭包保证可达性，256 对齐后**直接切片量化后的字节行（零反量化）**，重映射特殊 token ID；out-of-profile 语言退化为 byte-fallback 而不会 <unk> 失败。
3. **架构/角色非对称混合量化**: SLIM-Q-4M（仅嵌入 Q6_K→Q4_K + 剪枝，全 block Q4_K_M）；SLIM-Q-24R（24 层中保护 6 个 full-attention block、boundary 层与全部 attention/SSM 投影于可 repack 的 Q4_0，仅内部 DeltaNet FFN 压 Q2_K）；MoE 角色保护（ffn_down_exps/shared expert/attention 保 Q4_0，gate/up 专家压 Q2_K，3.2 GiB 档 80.0% 优于层区间切片的 76.5%）。
4. **配对统计协议**: 同一 session 记录逐题 pass/fail 数组，精确双向 McNemar 检验 + Wilson 95% CI；Holm–Bonferroni 校正后所有显著对比仍显著。
5. **kernel 工程闭环**: 自研 ARM64 NEON q2_K_8x8 repack 内核（pp128 +19.4%），并向上游 llama.cpp 提交 100 行静态 repack 原型（零文件开销、消除运行时 VmHWM 翻倍）。

## 实验设计与结果

- **平台**: RTX 4060（200-case）、NVIDIA L4（BF16/F16 源头 14 配置公共基准）、x86 AVX2、Google Pixel 7 Pro（真机 Tensor G2）。
- **200-case 确定性套件**（100 工具调用 + 100 Q&A，temperature=0）：SLIM-Q-4M 1020.7 MiB（−16.4%）保持 83.0% 准确率、CPU tg64 +18.5%；SLIM-Q-24R 820.0 MiB（−32.9%）80.0%、tg64 +32.9%；ZH+EN 剪枝前后 200-case 通过数完全相同（156/200）。
- **受控 F16 源头公共基准**（全量 602–603 chunk WikiText-2 + BFCL-200 + MMLU-300）：剪枝 248,320→182,528 token 仅 +0.0011 BPB、MMLU/BFCL 0/300、0/200 不一致（24R 为 1/300）、GPU 墙钟时间 −19.2%~−21.2%；剪枝 IQ4_XS（982.0 MiB）达 BFCL 72.5%/MMLU 46.3%，与 3.7 GiB F16 在 BFCL 上无显著差异（McNemar p>0.05）。
- **Pixel 7 Pro 2×2 因子分解**: prune-only +8.9% tg64、embd-only +13.4%、组合 +19.4% 且 VmHWM −428.5 MiB；ik_llama.cpp 离线静态 repack 彻底消除运行时 RAM 翻倍（VmHWM 1.09–1.11× 文件大小 vs 上游 1.88–2.11×）。
- **关键发现——perplexity 与工具调用脱敏**: Q4_K_M BPB 0.8662 接近 F16 的 0.8636，但 BFCL 仅 42.5%（F16 70.5%），而 BPB 略差的 IQ4_XS（0.8687）BFCL 65.5%——BPB/MMLU/BFCL 必须联合评估。
- **sub-900 MiB 边界**: SLIM-Q-24R（852.1 MiB）BFCL 50.5% 胜同尺寸剪枝 IQ3_M（39.5%，McNemar p<0.05），但 MMLU 25.0% 显著落后（39.3%）——工具路由 vs 事实记忆的明确分工结论。

## 局限性与未来展望

1. 表 1/3/4 与 6.4 节用 --allow-requantize 二次量化发布版 GGUF（表 2 为严格 BF16/F16 源头）；未在 200-case 私有套件上跑剪枝 IQ4_XS/Q4_0；与 AWQ/GPTQ/SpinQuant 等非 GGUF 方案未直接对比。
2. Pixel 7 Pro 的 10-case 端到端检查为单次功能 sanity check；iOS Metal 剖析留作未来工作。
3. SLIM-Q-24R 以 MMLU 事实记忆（25.0%）换取工具路由；自研 NEON 内核 tg64 −10.2%；ik_llama.cpp 绝对 tg64 仍落后上游（12.20 vs 21.05 t/s）；脚本域剪枝在非 ZH+EN 语言上产生 byte-fallback 膨胀。
4. 跨 launch 有 1–4 题的漂移（CUDA reduction 顺序非确定），临界对比需重复 launch 确认。
5. 未来方向: 非 GGUF 量化族对比、iOS Metal、重复 launch 验证、把静态 repack 推进上游主线。

## 学术启发

1. **"kernel 可用性"应成为混合精度分配的显式约束**——精度分配不是纯精度问题，而是精度×kernel×内存足迹的三方博弈；这把量化研究从"算法侧"拉到"系统-算法协同侧"。
2. **词表剪枝是移动端 LLM 压缩被低估的一轴**: 免重训、零反量化、与任意 block 量化正交可组合，且 BPB 几乎无损——对 embed 占比高的小模型，性价比可能高于再降 1 bit。
3. **评估指标的教训值得铭记**: BPB 接近无损 ≠ 任务无损（工具调用对结构化输出的 logit 扰动极其敏感），做 PTQ 评估时应始终联合 perplexity/判别任务/结构化输出任务。
4. 配对 McNemar + Wilson CI + Holm 校正的统计协议是小样本评测的实用范式，值得复用到自己的压缩实验中。
