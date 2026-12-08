# Where Do My Picojoules Go? Characterizing and Modeling Energy-Optimal SM Settings for Transformer Workloads

- **arXiv ID**: 2612.10019
- **提交日期**: 2026-12-06（v1，abs 页 Submission history）
- **主分类**: cs.AI（Transformer 能耗建模 / DVFS）
- **分析日期**: 2026-12-09

## 核心速览

- **研究主题**: 刻画并建模 Transformer 工作负载的能量最优 SM/频率设置：能耗-运行时的 Pareto 权衡与轻量预测模型。
- **一句话总结**: 在 NVIDIA Ampere A30 上对代表性 transformer decoder 层配置 × 多种序列长度做密集 SM-频率扫描：最小能耗 Pareto 点中位数节能约 16%（代价是中位数 16% 运行时增加，层间变异大）；轻量随机森林预测运行时/平均功率/能耗 MAPE <4.2%，支持 DVFS 设置的离线高效探索；GPU 频率扫描呈特征性 U 形能耗-频率曲线。

## 研究背景与动机 (Background & Motivation)

- DVFS 设置的能量最优性：既有 U 形曲线经验提示存在能量最优点；内核级吞吐/功率模型（指令数、内存流量、微架构参数）可预测个体 kernel。
- 近期：性能计数器+ML 预测特定应用功率/运行时；roofline 分析扩展能耗维度；Transformer 能耗行为研究；FLOPs+内存流量的成本模型（含架构特定校准）；SLO 感知 DVFS 控制器（解码迭代粒度）；GreenLLM 分 prefill/decode 阶段 DVFS。
- 缺口：系统性量化 transformer 工作负载的运行时-能量 Pareto 权衡并给出从业者指导。

## 核心方法与创新点 (Methodology & Innovations)

1. **密集 SM-频率扫描**: A30 上 decoder 层配置 × 序列长度。
2. **内核级剖析洞察**: 提炼从业者指导。
3. **随机森林预测器**: 运行时/功率/能耗 MAPE <4.2%。
4. **U 形曲线验证**: 能量最优频率的存在性量化。

## 实验设计与结果 (Experiments & Results)

- **Pareto 点**: 中位节能 ~16% @ 中位 16% 运行时增加。
- **预测精度**: <4.2% MAPE。
- **变异性**: 层间差异显著（指导需分层）。

## 局限性与未来展望 (Limitations & Future Work)

- 限于 Ampere A30，新架构（Hopper/Blackwell）的曲线形状待验。
- 扫描成本靠随机森林缓解，但最优点随模型/序列长度漂移。
- 与压缩方法的交互（低比特模型能量曲线）未做。

## 学术启发 (Takeaways for My Research)

1. **能耗-延迟是压缩的第三维**: 量化/剪枝论文常报精度-速度，能量 Pareto（16% 节能 @16% 延迟）是免费的对比基线——压缩收益应超过 DVFS 调参收益才有意义。
2. **MAPE<4.2% 的随机森林**说明能耗建模无需重基础设施，轻量模型足够离线探索。
3. 层间变异提示：分层 DVFS 与分层压缩（混合精度、层剪枝）的协同是高效推理的完整图景。
