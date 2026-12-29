# arXiv 模型压缩日报（量化深度精读 + 全类基础分析）

- **报告日期（R-1）**: 2026-12-29
- **运行日（R）**: 2026-12-30（本地时区 Asia/Shanghai）
- **检索窗口**: R-3 ~ R-1 = 2026-12-27 ~ 2026-12-29（三个完整自然日，按 abs 页 Submission history 的 v1 真实提交时间归入，公告日期不作依据）
- **仓库**: reading_machine ｜ 分支: feature/arxiv-daily-2026-12-30

## 一、去重审计（最高优先级）

| 审计项 | 数值 |
|---|---|
| 扫描的历史远端分支 origin/feature/arxiv-daily-* | 78 个 |
| 历史已分析规范化 ID 集合（以各分支 tech_analysis.md 实际存在为准） | 1308 个 |
| 本次三天窗口 v1 候选总数 | 702 篇（12-27: 210 / 12-28: 392 / 12-29: 100） |
| 窗口内语义相关（关键词预筛+人工复核后） | 27 篇（12-27: 11 / 12-28: 11 / 12-29: 5） |
| 窗口内与历史重复的 ID（已排除） | 0 个（27 篇与历史 1308 个 ID 交集为空，已程序化校验） |
| 关键词预筛命中并人工复核 | 134 篇 |
| 零关键词命中标题逐条语义复核 | 568 篇（未新增入选） |
| 本次新增分析 | 27 篇（量化 6 精读 + 剪枝 1 + 其他 20 基础分析） |

**窗口说明**：运行日（本地周二）五分类 /new 页最新公告日为 2026-12-29（周一公告，美东 12-29 8:00，对应本地晚间）；12-29 公告覆盖 v1=12-26/27/28 的积累提交，因此窗口候选集中于 v1=12-27（210）与 v1=12-28（392）；v1=12-29 的 100 篇为 12-29 公告中本地 12-29 晚间之后的提交。12-30（周二）的公告尚未发布，v1=12-30 提交将由下一轮窗口回查。

## 二、逐日分布与分类

- 新增按 v1 提交日：2026-12-27 → 11 篇；2026-12-28 → 11 篇；2026-12-29 → 5 篇
- 按类别：量化 6 篇；剪枝 1 篇；蒸馏 0 篇；其他 20 篇
- 按分析级别：六节深度精读 6 篇（全部 quantization）；三节基础分析 21 篇

## 三、论文总表（27 篇新增）

| arXiv ID | 标题 | 类别 | 级别 | v1 日期 | 精度 | 压缩 | 创新 | 复现 |
|---|---|---|---|---|---|---|---|---|
| 2612.43177 | Bits Are Cheap, Dimensions Are Not: Compression Hurts Language Models by Erasing Their Own Signal | 量化 | 深度精读 | 2026-12-27 | 9 | 7 | 9 | 7 |
| 2612.44317 | PaceKV: Progressive Coding of Shared Activations for Autoregressive Video Diffusion | 量化 | 深度精读 | 2026-12-28 | 8 | 8 | 8 | 6 |
| 2612.44512 | QUESO: Storage-Assisted Quantization Error Compensation for On-Device LLM Inference | 量化 | 深度精读 | 2026-12-28 | 8 | 7 | 8 | 5 |
| 2612.44586 | QRPE: Taming Quantization Errors via Quantization-guided Relative Prompt Evolution | 量化 | 深度精读 | 2026-12-28 | 7 | 6 | 8 | 6 |
| 2612.44913 | KV-Kashin: Codebook-Free Two-Bit KV-Cache Compression | 量化 | 深度精读 | 2026-12-28 | 9 | 9 | 8 | 6 |
| 2612.45276 | Extracting a Bit More from Microscaling Formats | 量化 | 深度精读 | 2026-12-29 | 8 | 8 | 8 | 4 |
| 2612.45159 | SPARSE: Training-Free Splat Pruning And Merging with Ray and Spatial Error Bounds | 剪枝 | 基础分析 | 2026-12-29 | 7 | 8 | 7 | 6 |
| 2612.42997 | HAPC: History-Aware Probe Correction for Query-Agnostic KV Cache Compression | 其他 | 基础分析 | 2026-12-27 | 8 | 8 | 7 | 8 |
| 2612.43014 | Small Vectors, Lost Meaning: Why Embedding Compression Reverses Fine-Grained Decisions that Benchmarks Miss | 其他 | 基础分析 | 2026-12-27 | 8 | 7 | 8 | 7 |
| 2612.43237 | WIDE: In-Cache Decompression for High-Bandwidth Weight Delivery in LLM Decoding | 其他 | 基础分析 | 2026-12-27 | 7 | 8 | 7 | 3 |
| 2612.43245 | Rethinking Forward Noising: Calibrating Perturbation Directions for Training-Free Diffusion-Based Dataset Distillation | 其他 | 基础分析 | 2026-12-27 | 7 | 7 | 7 | 6 |
| 2612.43246 | Mind the Covariance: Symmetric Positive Definite Manifold Recovery for Dataset Distillation | 其他 | 基础分析 | 2026-12-27 | 7 | 7 | 8 | 5 |
| 2612.43259 | You Cannot Distill What You Cannot See: Fast Pre-LLM Visual Token Routing for Multimodal LLMs | 其他 | 基础分析 | 2026-12-27 | 8 | 7 | 8 | 6 |
| 2612.43334 | ResKV-Tree: Residual KV-Caching Tree For Streaming Video Understanding | 其他 | 基础分析 | 2026-12-27 | 7 | 8 | 7 | 5 |
| 2612.43371 | Knock! Knock! Nobody Home: KV Pages Evicted for Good, Revealing Only Length | 其他 | 基础分析 | 2026-12-27 | 8 | 8 | 8 | 7 |
| 2612.43485 | Learning Progressive Frame Compression in Speech Encoders | 其他 | 基础分析 | 2026-12-27 | 7 | 7 | 6 | 6 |
| 2612.43487 | Learning to Correct Attention Output for Key-Value Cache Merging | 其他 | 基础分析 | 2026-12-27 | 8 | 8 | 7 | 5 |
| 2612.43732 | CacheAdapter: Accelerating Diffusion Transformers via Step-Level Feature Distillation | 其他 | 基础分析 | 2026-12-28 | 8 | 8 | 7 | 6 |
| 2612.43859 | Venice: Universal Spectral Rate-Distortion Quantization Framework for Vector Search | 其他 | 基础分析 | 2026-12-28 | 8 | 9 | 8 | 6 |
| 2612.43935 | YuLan-Hybrid: A MoE Language Model with Hybrid Linear and Sparse Attention | 其他 | 基础分析 | 2026-12-28 | 7 | 7 | 6 | 4 |
| 2612.44438 | Fixed-Group Temporal Compression Breaks Cross-Shot Binding | 其他 | 基础分析 | 2026-12-28 | 7 | 6 | 7 | 6 |
| 2612.44502 | TAC-4DGS: Trajectory-Aware Compression for Rate-Distortion Optimized 4D Gaussian Splatting | 其他 | 基础分析 | 2026-12-28 | 8 | 9 | 7 | 5 |
| 2612.44671 | ModuleFit: Preserving Module Composition in Model Merge | 其他 | 基础分析 | 2026-12-28 | 8 | 7 | 8 | 5 |
| 2612.44916 | Same Text, Different Cache: Characterizing KV Cache Interventions in LLM Agents | 其他 | 基础分析 | 2026-12-28 | 6 | 7 | 6 | 7 |
| 2612.45180 | Learn from Your Better Self: On-Policy Recovery for Sparse Language Models | 其他 | 基础分析 | 2026-12-29 | 8 | 8 | 8 | 6 |
| 2612.45341 | VAMANA4D: Compact 4D Gaussian Splatting from Casual Videos | 其他 | 基础分析 | 2026-12-29 | 7 | 9 | 7 | 4 |
| 2612.45354 | DSparse: Long-Context KV Retrieval for Parallel Speculative Decoding | 其他 | 基础分析 | 2026-12-29 | 8 | 7 | 8 | 5 |

评分（1-10）依据见第五节；分析全文见 papers/2026-12/<类别>/<arxiv_id>/tech_analysis.md。

## 四、新增论文一句话结论（27 篇，6 篇精读在前）

- **2612.43177** Bits Are Cheap, Dimensions Are Not: Compression Hurts Language Models by Erasing Their Own Signal：Bits Are Cheap, Dimensions Are Not：把压缩误差正交分解为信号擦除与不相关噪声，LM 对噪声耐受、对擦除极敏感（460 设置上合成扰动 96% 情况复现输出 KL≤1.5×），据此修复亚 2-bit KV cache，1-bit 下 GSM8K+HumanEval 28.3%→48.4%
- **2612.44317** PaceKV: Progressive Coding of Shared Activations for Autoregressive Video Diffusion：PaceKV：自回归视频扩散共享 K/V 的渐进式编码——越靠前 token 分配越多比特，固定峰值 cache 预算下 84 帧 LPIPS 较 BF16 降 43.8%，比 XQuant-2 匹配峰值下 LPIPS 降 56.4–62.8%
- **2612.44512** QUESO: Storage-Assisted Quantization Error Compensation for On-Device LLM Inference：QUESO：W4 残差驻留存储层、在投机解码/块扩散的内存空档预取做误差补偿，配合自适应精度选择与 GPU GEMM kernel，平均约 5% 吞吐损失下显著降量化误差
- **2612.44586** QRPE: Taming Quantization Errors via Quantization-guided Relative Prompt Evolution：QRPE：以量化输出 KL 为奖励（无 ground-truth 标签的相对比较）进化校准 prompt，Qwen3-8B INT4 下五个常识/科学基准平均较 GPTQ +1.19 分、较 FAQ +0.62 分，随机奖励对照全面落败
- **2612.44913** KV-Kashin: Codebook-Free Two-Bit KV-Cache Compression：KV-Kashin：免码本 Kashin 表示（2 符号向量×正交基+标量增益，2.125 bits/element）+ 查询加权符号精化，H200 上 KV 容量较 BF16 扩 6.9×、端到端吞吐最高 1.3×
- **2612.45276** Extracting a Bit More from Microscaling Formats：MXpand(4,6)：MX 格式格点由高位宽指数位（E3M2）定义+有损映射+逐块共享码本索引，保持 MXFP4 的 4.25 BPV 却按 MXFP6 执行，Llama 3.1 405B 单 GPU 可运行、单卡吞吐达双卡 FP8 的 1.74×
- **2612.45159** SPARSE: Training-Free Splat Pruning And Merging with Ray and Spatial Error Bounds：SPARSE：混合权重覆盖导出 3DGS 剪枝数量 + KL 形状项矩匹配做基元合并，10% 预算下较各数据集最强免训练基线 PSNR +1.3/1.1/1.6 dB
- **2612.42997** HAPC: History-Aware Probe Correction for Query-Agnostic KV Cache Compression：HAPC：免训练 KV cache 重分配——KVzip 内存集中于少数复制文本 head、其余近乎空置，按 5 个通用问题注意力修正后 20% 内存下 3B–12B 四基准平均性能大幅回升
- **2612.43014** Small Vectors, Lost Meaning: Why Embedding Compression Reverses Fine-Grained Decisions that Benchmarks Miss：嵌入压缩的否定脆弱性：57 设置×10 编码器上二进制码保 97% 基准性能却翻转 30% query–document 否定决策（对照至多 7%），几何结构解释失效模式
- **2612.43237** WIDE: In-Cache Decompression for High-Bandwidth Weight Delivery in LLM Decoding：WIDE：解码器每周期持续重建 64 个 FP16 权重（2× Vortex）的片上权重生成 SRAM 架构，batch 16/1024 prompt token 下建模 decode
- **2612.43245** Rethinking Forward Noising: Calibrating Perturbation Directions for Training-Free Diffusion-Based Dataset Distillation：FoNC：潜质心锚定+定向扰动对齐+预览引导块过滤三步校准前向加噪，三种反向去噪基线在 ImageNette/Woof/IN-100 平均 Top-1 +2.4/+1.8
- **2612.43246** Mind the Covariance: Symmetric Positive Definite Manifold Recovery for Dataset Distillation：SPDMR：代表性协方差邻域初始化+log-Euclidean 对齐+切空间散布匹配的数据集蒸馏，多基准平均超亚军 2.3 分，首次把 SPD 流形引入数据集蒸馏
- **2612.43259** You Cannot Distill What You Cannot See: Fast Pre-LLM Visual Token Routing for Multimodal LLMs：ForeRoute：离线蒸馏中层注意力训路由器（无需在线 rollout），推理融合预测相关性与视觉显著性做并行 top-K 选择+局部合并，三 MLLM 35% 保留率保持 96.5–98.8%
- **2612.43334** ResKV-Tree: Residual KV-Caching Tree For Streaming Video Understanding：ResKV-Tree：构建期 KV-NMS 去冗+残差提升到父节点，问答期 best-first 按需检索，流式+离线基准兼顾压缩与全历史可用性
- **2612.43371** Knock! Knock! Nobody Home: KV Pages Evicted for Good, Revealing Only Length：EvictOnce：证明 KV 驱逐的查询独立最优性并分类 14 种驱逐分数（查询依赖型在线决策损失高达 46.15 点），368 行 Python 接入 vLLM 即提速
- **2612.43485** Learning Progressive Frame Compression in Speech Encoders：语音 LLM 帧合并/剪枝：Whisper-small 与 Qwen3-ASR 上两种学习策略同改善任务性能与延迟，合并策略普遍优于相似度合并
- **2612.43487** Learning to Correct Attention Output for Key-Value Cache Merging：KV 合并闭式解修正：score 端学习残差+value 端低秩协方差修正项，slot 增量更新，cache 压缩下保注意力输出
- **2612.43732** CacheAdapter: Accelerating Diffusion Transformers via Step-Level Feature Distillation：CacheAdapter：少量文本 prompt、无需真值、每 backbone 一次性几 GPU 小时训练特征缓存，FLUX.1-dev 12B 上 5.82× 加速且 GenEval 61.4→64.8
- **2612.43859** Venice: Universal Spectral Rate-Distortion Quantization Framework for Vector Search：Venice：Shannon 率失真闭环——谱解相关、注水 bit 预算、敏感度均衡并修正内积失真收缩，五基准×六 codec 上 4/2/1-bit 全制度提升
- **2612.43935** YuLan-Hybrid: A MoE Language Model with Hybrid Linear and Sparse Attention：YuLan-Hybrid：2.42B dense 经约 1T token 三阶段改造为 hybrid 模型，数学/编码/agentic 基准有竞争力的技术报告
- **2612.44438** Fixed-Group Temporal Compression Breaks Cross-Shot Binding：MiniCPM-V-4.5 Post-ViT key-only 时间嵌入致近对称池化（cos=0.997）跨镜头绑定掉 14.7 分，最优连续划分 1× token 恢复 75%
- **2612.44502** TAC-4DGS: Trajectory-Aware Compression for Rate-Distortion Optimized 4D Gaussian Splatting：TAC-4DGS：数据自适应对数压扩+帧间 delta 旋转编码+参考帧位置减法的 4DGS 码流，N3V/Technicolor 上较 SOTA 4DGS 大幅压缩
- **2612.44671** ModuleFit: Preserving Module Composition in Model Merge：ModuleFit：逐层闭式拟合+组件级拟合的免训练专家合并，每专家仅几百条无标注 prompt，六个 Qwen3.5-9B 专家合并达专门化平均性能
- **2612.44916** Same Text, Different Cache: Characterizing KV Cache Interventions in LLM Agents：KV 干预分析：删除至多 81.4% 上下文使 agent 下一步动作改变量较删全部历史少至少 83.7%，被低估的 cache 压缩安全空间
- **2612.45180** Learn from Your Better Self: On-Policy Recovery for Sparse Language Models：SparseOPD：on-policy 蒸馏恢复稀疏 LLM，超交叉熵恢复与固定轨迹蒸馏，AIME 2026 上 Qwen3-14B 反超稠密，1.73× 请求级加速
- **2612.45341** VAMANA4D: Compact 4D Gaussian Splatting from Casual Videos：VAMANA4D：bbox 对齐动态 triplane 使标准视频 codec 高效压缩 4D 表示，较最强基线小至少 113× 且质量持平，发布 Everyday4D 基准
- **2612.45354** DSparse: Long-Context KV Retrieval for Parallel Speculative Decoding：DSparse：检索 key 旋转对齐 draft 槽位+每 draft 层至多 attend 32 条目，三 target 上 greedy 平均接受长度较 DFlash 2 提升 14.9–21.2%

## 五、评分依据

### 量化（深度精读，6 篇）

- **2612.43177**（精度9：1-bit 修复后 GSM8K+HumanEval 28.3%→48.4%（未压缩 67.5%），460 设置合成扰动 96% 复现 KL；压缩7：面向亚 2-bit KV cache 的修复算法而非新码率；创新9：首次把压缩误差正交分解为擦除/噪声并统一精度与秩；复现7：机制级单层验证吻合（擦除占比 25.4% vs 论文 36%），λ>1 区间未复现已如实记录）
- **2612.44317**（精度8：84 帧 LPIPS 较 BF16 降 43.8%，三 backbone 一致；压缩8：固定峰值 cache 预算；创新8：信息论渐进编码 schedule 用于视频扩散共享激活；复现6：等预算单层机制验证方向全对）
- **2612.44512**（精度8：平均约 5% 吞吐损失下显著降量化误差；压缩7：残差驻留存储层、主内存零增加；创新8：把存储层级纳入量化误差补偿闭环；复现5：系统侧（预取调度、GEMM kernel）无法在数值模拟复现）
- **2612.44586**（精度7：INT4 五基准较 GPTQ +1.19 分，幅度中等；压缩6：校准选择不直接压缩权重；创新8：无 ground-truth 的相对比较奖励+进化式 prompt 搜索；复现6：单层 W4 进化验证 KL 单调下降）
- **2612.44913**（精度9：2.125 bits/element 下达 6.9× KV 容量、吞吐 1.3×；压缩9：免码本 2-bit 表示，当前最低码率档之一；创新8：Kashin 表示引入 KV cache+查询加权符号精化；复现6：单层重建误差 5.5× 优于 naive 2-bit）
- **2612.45276**（精度8：GPTQ 权重误差大幅降低、405B 单卡可运行；压缩8：同 4.25 BPV 按 MXFP6 执行；创新8：格点定义与存储位宽解耦（MXpand 映射+码本索引）；复现4：权重空间验证 95% 改善，内核/GPU 依赖强）

### 剪枝（1 篇）

- **2612.45159**（精度7：10% 预算 PSNR +1.3/1.1/1.6 dB；压缩8：90% 基元剪除；创新7：混合权重覆盖+KL 形状项矩匹配合并；复现6：3DGS 管线公开可局部复现）

### 其他（基础分析，20 篇）

- **2612.42997**（免训练、5 通用问题注意力即修正 head 失衡，20% 内存四基准大幅回升；复现门槛极低，8/8/7/8）
- **2612.43014**（发现二进制嵌入码翻转 30% 否定决策而基准无感，失效模式分析扎实；8/7/8/7）
- **2612.43237**（2× Vortex 的片上权重生成架构，纯硬件贡献；RTL 级复现门槛高，7/8/7/3）
- **2612.43245**（三步校准前向加噪，三基线 Top-1 +2.4/+1.8；方法组件清晰可复现，7/7/7/6）
- **2612.43246**（SPD 流形首次引入数据集蒸馏，平均超亚军 2.3 分；几何工具链门槛高，7/7/8/5）
- **2612.43259**（离线蒸馏路由器+视觉显著性，35% 保留率 96.5–98.8%；需 MLLM 训练，8/7/8/6）
- **2612.43334**（构建期去冗+问答期按需检索的树形 KV，流式离线兼顾；系统组件多，7/8/7/5）
- **2612.43371**（理论证明+14 种驱逐分数分类+368 行接入 vLLM，工程与理论俱佳；8/8/8/7）
- **2612.43485**（帧合并/剪枝同改善性能与延迟，合并优于相似度合并；中等规模可复现，7/7/6/6）
- **2612.43487**（KV 合并闭式解的学习修正，score 残差+value 低秩协方差；8/8/7/5）
- **2612.43732**（每 backbone 几 GPU 小时训缓存，FLUX.1-dev 5.82× 加速且 GenEval 反升；8/8/7/6）
- **2612.43859**（率失真闭环向量量化，五基准×六 codec 全制度提升，压缩方向最系统；8/9/8/6）
- **2612.43935**（hybrid 模型技术报告，约 1T token 训练，信息量大但复现需算力；7/7/6/4）
- **2612.44438**（诊断 key-only 时间嵌入的近对称池化缺陷并提出连续划分修复；问题发现型，7/6/7/6）
- **2612.44502**（轨迹感知 4DGS 码流，对数压扩+delta 编码；压缩比突出，8/9/7/5）
- **2612.44671**（逐层闭式拟合的免训练专家合并，几百条 prompt 即可；8/7/8/5）
- **2612.44916**（agent KV 干预分析，量化压缩安全空间，测量研究；6/7/6/7）
- **2612.45180**（on-policy 蒸馏恢复稀疏 LLM，14B 反超稠密+1.73× 加速，稀疏恢复方向最佳；8/8/8/6）
- **2612.45341**（bbox 对齐动态 triplane+标准视频 codec，≥113× 且发布基准；渲染管线重，7/9/7/4）
- **2612.45354**（draft 槽位对齐的稀疏检索投机解码，接受长度 +14.9–21.2%；8/7/8/5）

## 六、量化复现（Qwen3-0.6B，6 篇全部实跑）

全部复现位于 `scripts/quantization/<arxiv_id>/`（README.md + demo.py + 共享 `_common.py`），
环境 `/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU），模型权重走本机 HF 缓存；
均为单层/小张量数值模拟，未伪造端到端数字。核心实跑结果：

| 论文 | 验证结论 | 关键数字 |
|---|---|---|
| 2612.43177 | ✅ 擦除比噪声更伤输出（方向符合论文） | 1-bit 擦除占比 25.4%（论文 36%）；等 MSE 下维度丢弃 KL 8.685 vs 随机噪声 8.439。⚠️ λ>1「MSE 升 KL 降」区间未复现（单层小模型），README 已如实记录 |
| 2612.44317 | ✅ 渐进 schedule 方向全对 | 等预算 4.00 bit：均匀 0.01201 / PaceKV 渐进 0.01050 / 反向渐进 0.42406 |
| 2612.44512 | ✅ 残差补偿+自适应分配均有效 | W4 基线 0.01469 → 均匀残差 2-bit 0.00281；同预算自适应(2.5bit) 0.00148 vs 均匀交替 0.00171 |
| 2612.44586 | ✅ 进化校准 KL 单调降、随机对照发散 | QRPE 0.0771→0.0544（−29%）；random 0.0880→0.1515 |
| 2612.44913 | ✅ Kashin 免码本表示+查询加权精化 | key relMSE：naive 2-bit 0.631 → Kashin 0.132 → 精化 0.115；注意力输出 0.442→0.079→0.067 |
| 2612.45276 | ✅ 同 4.25 BPV 扩展格点大幅降低误差 | MXFP4 relMSE 0.766 → MXpand(4,6) 0.036（−95.3%） |

修复记录：44586 初版把 KL 降序误当「最优」（已改升序）、量化器跨组补偿广播错误（改组内逐列对角补偿）；
44913 初版误取注意力输出当权重矩阵、固定增益盲目翻转符号使误差反升（改坐标下降+加权最小二乘增益重估）；
44512 初版自适应策略把半数行压到 1-bit 导致更差（改敏感度 top-1/4 给 4-bit、其余 2-bit）。
以上均在各 README「与论文对照/修复记录」节如实写明。

## 七、整体分析

**本窗口主题："KV cache 压缩的系统化与非均匀分配"**。27 篇新增中 12 篇直接围绕 KV/上下文缓存（42997/43014/43334/43371/43487/43732/44317/44512/44913/44916/45180/45354），加上量化主线 6 篇中的 4 篇（43177/44317/44512/44913）均涉及非均匀比特/存储分配——**均匀策略在异构结构（head、token、层、存储层级）上系统性次优**已是本轮最稳定的结论：HAPC 修正 head 失衡、PaceKV 按位置渐进、QUESO 按敏感度分残差比特、Venice 注水 bit 预算、MXpand 按指数位定义格点。

**精度效果**：量化六篇中 43177（1-bit 修复 +20.1 点）与 44913（6.9× 容量且吞吐正收益）最亮眼；other 中 45180（稀疏 LLM on-policy 恢复，14B 反超稠密）与 43732（缓存加速且 GenEval 反升）属于"压缩不降反升"的代表。

**压缩倍率**：KV-Kashin 2.125 bits/element（≈7.5× vs BF16）、VAMANA4D ≥113×、TAC-4DGS 与 Venice 在各自模态把码率推向新前沿；硬件侧 WIDE 每周期 64 权重重建代表"片上解压"路线。

**创新性**：43177 的擦除/噪声正交分解是本轮理论贡献最强者（解释了为什么 MSE 指导压缩会误判，并统一了量化与降维）；43371 把 KV 驱逐问题证明到"查询独立最优"并给出 14 种分数的分类学；43859 把 Shannon 率失真闭环引入向量检索量化。

**可复现性**：6 篇量化复现全部实际运行并通过机制级验证（1 篇部分复现已注明）；基础分析中 42997（免训练 5 问题修正）与 44916（纯测量）复现门槛最低，43935（1T token）与 43237（RTL）门槛最高。

## 八、检索证据（arXiv 官方 HTML 网页，未使用 API）

- 分类页扫描：cs.LG、cs.CL、cs.CV、cs.AI、cs.AR 的 /list/<cat>/new 与 /list/<cat>/recent（含 cross-lists 与分页），共 44 个列表页快照，条目 561（new）+1253（recent，去重后窗口内逐条处理）
- abs 页抓取：1530 篇成功、0 失败；v1 提交时间取自各 abs 页 Submission history
- 语义判定：关键词预筛 134 篇全部人工复核 + 568 篇零命中标题逐条复核；关键词仅用于排序复核，不作召回门槛
- 归窗：v1∈{12-27, 12-28, 12-29} 候选 702 篇；语义相关 27 篇；与 78 个历史分支 1308 个已分析 ID 交集为 0
- 阳性对照：recent 页可见窗口外相邻日期条目，确认分页覆盖完整；12-30 公告未发布属正常时序，相关提交由下一轮窗口回查

## 九、证据链接

- 分析所引数字均来自各论文 arXiv 摘要与 abs 页（https://arxiv.org/abs/<id>）；基础分析未读全文处已在各 tech_analysis.md 标注证据边界。
- 历史去重集合来源：78 个远端 feature/arxiv-daily-* 分支 papers 树中的 tech_analysis.md（metadata 有 ID 而无论文树者不视为已完成）。
