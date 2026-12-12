# FR-FP4: Designing a Fault-Resilient FP4 Quantization for LLMs

- **arXiv ID**: 2612.15379
- **提交日期**: 2026-12-10（v1，abs 页 Submission history）
- **主分类**: cs.LG（LLM 权重量化 / FP4 容错）
- **分析日期**: 2026-12-11
- **分析级别**: 精读（quantization）

## 核心速览

- **研究主题**: FP4 量化 LLM 在硬件位翻转故障（bit-flip fault）下的容错性——首个联合刻画 FP4 权值格式、scale 格式与 group size 对故障敏感度影响的系统研究，并据此设计容错 FP4 格式 FR-FP4。
- **一句话总结**: 通过对 E3M0/E2M1/E1M2 权值格式、FP32/FP16/E4M3/E8M0 scale 格式、G∈{16,32,64,128} group size 的大规模故障注入实验，发现 E2M1 权值 + FP16 scale + 小 group 最抗故障；FR-FP4 据此采用"行级 outlier 感知混合 scale/group"设计（outlier 行用 g=16+FP16 scale，其余行 g=64+E4M3 scale），在 LLaMA-3.1-8B 3% 权重故障下把相对困惑度 R_ppl 从 15.98（E4M3 基线）降到 4.64、较 NVFP4 低 3.96×，存储开销仅 0.71%–1.18%（对比每权重 Hamming 码 72.72%）。

## 研究背景与动机 (Background & Motivation)

- LLM 进入自动驾驶、医疗等安全关键场景，硬件故障（辐射、老化、制造缺陷、电压波动）会静默篡改模型参数并跨层传播；FP4 单比特故障影响更大（单比特覆盖动态范围比例更高）。
- 现有容错手段（ECC）对 FP4 代价过高：对每个 FP4 权重加 Hamming 码至少增加 3 bit，存储开销约 75%，基本抵消 FP4 收益；FTApprox、SERA-Float 等只覆盖到 FP8。
- 作者的先导实验（图 1，Qwen3-0.6B-Base，MSB 权重故障 0.5%、8 个 FP4 权重打包每 32-bit 字）显示：TurboQuant 与 PMPD（即便 PMPD 配置为无故障困惑度 <30）故障后困惑度分别达 220.86 与 217.94，而 32-bit 字 SECDED 为 70.45——说明混合精度/动态精度路线不为容错设计，亟需对 FP4 格式本身做容错导向的系统刻画。

## 核心方法与创新点 (Methodology & Innovations)

1. **故障模型与注入方法**: 把硬件故障抽象为权值/scale 操作数上的单比特翻转（XOR MSB mask），聚焦符号位（MSB）最坏情形；指数位注入在 3 个模型上 >50 次试验中有 70%+ 产生 NaN/Inf（属于可检测故障），尾数位影响小。故障比例 f 从 10⁻⁴% 到 3%，每组 10 次独立试验报均值与标准差，指标为相对困惑度 R_ppl（故障后/故障前）。
2. **系统刻画三维设计空间**: 权值格式（E3M0/E2M1/E1M2）、scale 格式（FP32/FP16/E4M3/E8M0）、group size（16/32/64/128）。关键发现：
   - **权值格式**: f=2×10⁻³% 时 E2M1 的 R_ppl=1.01，优于 E3M0（1.25）与 E1M2（2.56）——E2M1 在动态范围与精度间最平衡；
   - **group size**: 均值相近但方差差异大，G=64 方差最低（f=0.2% 时 σ=0.006，G=16/32/128 分别为 0.035/2.44/0.01）；
   - **scale 格式**: f=0.5% 权重故障下 FP16 的 R_ppl=1.55，优于 FP32（2.02）、E4M3（1.57），远优于 E8M0（9.04）；E8M0 在 scale 故障 f=10⁻⁴% 时即达 O(10⁴)，f>10⁻³% 直接 NaN/Inf（无符号 MSB 是指数位，故障致指数级跳变）。
3. **FR-FP4 格式（行级 outlier 感知混合量化）**: 对权重矩阵 W∈R^{R×C}，用矩阵级 μ、σ 计算 z-score，**行 i 的 max_j|Z_ij|>τ（τ=6，高斯假设下约 4.33% 行）判为 outlier 行**；outlier 行用小组 g_FP16=16 + FP16 scale，非 outlier 行用 g_E4M3=64 + E4M3 scale；每组原始 scale = max|w|/6（6 为 E2M1 码本最大幅值），映射到最近可表示的 E4M3/FP16 值；权值统一量化到 E2M1。输出：E2M1 权值码 + 两套 scale 张量 + 行 mask + 元数据。
4. **低开销**: 相对"E2M1 + 每 64 权重一个 E4M3 scale"的常规 FP4，FR-FP4 总开销仅 0.710%–1.176%（含混合 scale、细粒度 outlier 分组与行 mask），因为 outlier 行只占 4.33%。
5. **与 ECC 的本质差异**: ECC 靠冗余比特检错纠错，FR-FP4 靠表示设计降低未纠正故障的应用层影响——1% 权重故障下 FR-FP4 R_ppl=2.25，优于 32-bit 字 SECDED 的 3.81（后者多位错字覆盖率降至 67.18%）。

## 实验设计与结果 (Experiments & Results)

- **模型与任务**: Qwen3-0.6B、LLaMA-3.1-8B、Phi3-medium-4k（WikiText 困惑度 + 下游），LLaVA-1.5-7B、Qwen2.5-VL-7B（VQAv2 R_acc）；对比 E4M3-scaled FP4、NVFP4（E2M1+E4M3 scale+G=16）、MXFP4（E2M1+E8M0+G=32）、TurboQuant、PMPD、SERA-Float 与 weight-Hamming/SECDED。
- **权重故障**（表 1）：LLaMA-3.1-8B f=3% 时 E4M3 基线 R_ppl=15.98±1.07 → FR-FP4 4.64±0.56；Qwen3-0.6B f=1% 时 3.41→2.56（1.33×）；Qwen3-0.6B 与 Phi3 在 f=3% 时两者都到 O(10³)（小模型对故障更敏感）。LLaMA-3.1-8B f=2%（约 1.6×10⁸ 个故障权重）时，WikiText 困惑度 2016.91→39.45，SQuAD F1 9.63%→41.45%。
- **scale 故障**（表 2）：LLaMA-3.1-8B f=3% 时 8.01±30.22 → 5.75±1.77；摘要口径"3% scale 故障下较纯 E4M3 scale 最高 1.39× 更低 R_ppl"。
- **对比 NVFP4/MXFP4**（图 7）：LLaMA-3.1-8B 3% 权重故障 FR-FP4 R_ppl=4.64，NVFP4 18.41、MXFP4 24.68；2% scale 故障 FR-FP4 2.11 vs NVFP4 2.18；MXFP4 在 f=10⁻³% 即 O(10⁴)。
- **VLM**: LLaVA-1.5-7B 权重故障 f 较高时 R_acc 0.69→0.85（相对 +23.2%），标准差 0.28→0.04；scale 故障 f=6% 时 0.49→0.55，σ 0.46→0.09。
- **无故障精度反而更好**: Qwen3-0.6B WikiText 35.30→29.26、ARC-E 52.36%→74.33%（相对纯 E4M3 scale），因为 outlier 组用 FP16 scale 降低量化误差。
- **消融**（图 9）：f=0.3% 时固定 G=64 混合 scale 的 R_ppl=149.97 vs FR-FP4 1.31——细粒度 outlier 分组本身是容错关键，不只是无故障质量；均匀 FP16 scale 也不行（f=0.4% 时 18.94 vs 1.5）；τ=6 最优（f=2% 时 16.64 vs τ=4 的 94.01、τ=8 的 34.85）。

## 局限性与未来展望 (Limitations & Future Work)

- 行 mask 与元数据假设受传统机制保护，元数据故障未分析；故障模型仅覆盖权值/scale 操作数级比特翻转，未覆盖计算单元（乘法器、指数对齐）故障与激活值故障。
- 仅评符号位最坏情形之外的指数/尾数位讨论较简；E8M0 需要强制非负反量化等管道改造，超出范围。
- 未涉及硬件实测（真实软错误率、SRAM/DRAM 故障分布），均为软件注入；端到端系统级验证（结合真实 Blackwell/Rubin 硬件 ECC）待做。
- FP16 scale 的 outlier 行依赖矩阵级统计离线计算，对动态适配/在线量化场景不适用。

## 学术启发 (Takeaways for My Research)

1. **"容错=格式设计"范式**: 不加任何冗余比特、仅靠 outlier 感知的混合 scale/group 即可获得优于 ECC 的 R_ppl，且附带无故障精度提升——提示量化格式设计应把故障传播（而非仅量化误差）作为一等目标，R_ppl 随 f 的相变点（10⁻¹% 附近）可作为格式验收指标。
2. **E8M0 的教训具有普遍性**: 纯指数 scale（MX 系）在故障下指数级失效，对追求"硬件友好 power-of-two scale"的方案是警示；FP16 scale 在 outlier 组上的性价比（4.33% 行换 1.33–3.96× 容错）值得在 AWQ/GPTQ 类方法中复用。
3. **实验方法学可复用**: 相对指标（R_ppl）+ 配对故障位置（identical fault locations across configs）+ 最差情形 10 trial 最大值报告，是量化鲁棒性评估的严谨模板；附录式逐格式消融（图 9）把"混合 scale 本身无效、细粒度 outlier 分组才关键"讲得干净。
4. 与系统协同：行 mask 仅 1 bit/行，与稀疏行格式天然兼容，未来可考虑与 2:4 结构化稀疏或 NVFP4 的 1D scaling 结合。
