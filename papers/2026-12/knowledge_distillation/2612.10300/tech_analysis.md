# FALD-Stereo: Frequency-Aware Low-Rank Distillation for Efficient Stereo Matching

- **arXiv ID**: 2612.10300
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.CV（立体匹配 / 低秩蒸馏）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 频率感知的低秩蒸馏（FALD）用于高效立体匹配：学生模型轻量、免教师部署，用注意力图把 cost volume 分配给高频细节分支与低频上下文分支。
- **一句话总结**: FALD-Stereo 学生仅用 34G MACs、RTX 3090 上 KITTI 分辨率 19 ms，取得 Scene Flow 0.48 EPE/1.99% Bad 3.0、KITTI 2015 1.72% D1-all，在轻量实时基线中精度-效率权衡优；场景流、KITTI、Middlebury、ETH3D 上报告学生单独精度/参数量/MAC/运行时（含零样本泛化）。

## 研究背景与动机 (Background & Motivation)

- 立体匹配从校准双目恢复度量深度；高精度模型部署成本高，近期工作降延迟但有限上下文削弱边界保持与模糊区域匹配。
- Fast-FoundationStereo 等支持模型压缩路线，但教师部署仍是成本。
- 动机：学生免教师部署，频率感知分配计算（细节 vs 上下文）。

## 核心方法与创新点 (Methodology & Innovations)

1. **频率感知聚合**: 注意力图把 cost volume 空间分配：V_h = A_h⊙V（高频）、V_l = A_l⊙V（低频），V_h+V_l=V。
2. **双分支设计**: 高频分支保持局部避免过平滑；低频分支用大感受野处理模糊平滑区。
3. **低秩蒸馏**: 教师知识以低秩形式蒸馏，学生轻量。
4. **诚实记账**: 报告学生单独精度、参数量、MAC、运行时（不含教师），零样本泛化到 Middlebury/ETH3D。

## 实验设计与结果 (Experiments & Results)

- **核心数字**: Scene Flow 0.48 EPE、1.99% Bad 3.0；KITTI 2015 1.72% D1-all；34G MACs、19 ms（RTX 3090，KITTI 分辨率）。
- **权衡**: 图 2 KITTI 2015 精度-运行时权衡（左下更优）。
- **泛化**: Middlebury、ETH3D 零样本。

## 局限性与未来展望 (Limitations & Future Work)

- 高频/低频分支的分配阈值与感受野选择是设计超参，任务自适应机制未探索。
- 19 ms 在 RTX 3090 上达标，但嵌入式平台（Jetson 级）未测。
- 教师依赖虽消除，低秩蒸馏的收益上限受教师-学生容量差限制。

## 学术启发 (Takeaways for My Research)

1. **"频率分流"是 cost volume 压缩的有效归纳偏置**: 高频保边界、低频保上下文——对任何多尺度代价聚合（含 LLM 的多层 KV 混合）有结构借鉴。
2. **免教师部署+诚实记账**（学生单独指标）应成为蒸馏部署论文的标准。
3. 34G MACs@19 ms 给出立体匹配轻量化的当前前沿坐标。
