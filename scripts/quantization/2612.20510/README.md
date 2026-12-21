# 原型量化协议复现：Prototype Quantisation（2612.20510）

## 论文
Prototype Quantisation for On-Device Open-Vocabulary Recognition: Protocols, Pitfalls, and Catalogue Capacity（v1 2026-12-13）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU）。取其 **嵌入矩阵 `embed_tokens`（[V, d]）** 作为"原型表"的等价物（每行一个向量、查表使用，与开放词汇原型表同构）。
- 复现论文核心发现：
  1. **存储协议对比**：每行一个 scale（"每类一个 scale"）vs **每坐标一个 scale**（每嵌入维度一个 scale，全表共享 d 个 scale），2/4-bit 对称量化；
  2. **高能坐标机理**：展示嵌入维度能量分布的极端不均匀性（论文归因于 CLIP 文本嵌入的单一高能坐标 × Matryoshka 前缀截断；此处验证 Qwen3 嵌入是否存在类似能量集中）；
  3. **容量-精度权衡**：表格存储预算（如 512KB 等价值）下两种协议可承载的目录规模与最近邻检索精度。
- 评测：相对 L2 误差 / 平均余弦相似度 / 合成类原型最近邻检索准确率（k-means 造类，量化后查表）/ 等预算容量对比。

## 运行
```bash
/usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）
1. 论文为 CLIP 类双编码器原型表 + 三教师编码器验证；本 demo 用 Qwen3-0.6B token 嵌入矩阵验证协议机制（每行 vs 每坐标 scale 的非对称收益）。
2. 检索任务为合成（嵌入行上的 k-means 造类），非真实开放词汇分类。
3. 结果记录于 `run.log`。


## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B；命令 `/usr/bin/python3 demo.py`；完整日志见 `run.log`。

- 能量集中度（embed_tokens [151936,1024]）：最强单坐标能量占比仅 0.51%，Top-8 累计 2.94%，能量变异系数 0.31——Qwen3 文本嵌入没有 CLIP 图像嵌入式的"单高能坐标"，论文"删除极少数坐标即可保护"的机理在文本嵌入上不成立，差异如实记录。
- 2-bit 原型量化检索：row-scale（每类一个 scale）cos=0.608、检索 acc=0.840，显著优于 coord-scale（每坐标一个 scale）cos=0.335、acc=0.188——"行共享 scale"假设在文本嵌入上仍显著优于逐坐标 scale。
- 4-bit：row cos=0.988/acc=0.996 vs coord cos=0.977/acc=0.998——高位宽下两者接近。

限制：demo 在嵌入矩阵的最近邻检索任务上评测（论文为图像嵌入零样本检索）；坐标级 scale 的存储开销未计入 acc。
