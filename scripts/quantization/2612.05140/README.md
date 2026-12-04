# Fixed-Point Smoothing for Group-Wise Quantization (arXiv:2612.05140) 复现

复现论文的核心算法——组-wise 量化下 smoothing scales 的**不动点联合精修**，
目标模型 **Qwen3-0.6B**（CPU，权重已缓存可离线加载）。

## 运行

```bash
python demo.py        # /usr/bin/python3（torch 2.8 + transformers 4.57）
```

## 论文背景与复现对应

论文面向 DiT 的激活平滑（SmoothQuant 一脉）：逐通道独立确定平滑缩放 s_j 在**组-wise
量化**（多个通道共享一个权重量化 scale）下是次优的——重缩放通道 j 会改变同组其他
通道的量化误差（耦合）。论文把最小化期望输出平方误差写成不动点问题 s = F(s)，
训练-free 迭代求解。

| 论文组件 | demo 实现 |
|---|---|
| smoothing（x/s、w·s） | `Smoother`：per-token 激活量化 × 组（group=128）权重量化——outlier 通道撑起 token scale，正是 smoothing 的作用点 |
| 逐通道独立基线 | `smoothquant_s`：s_j = amax_x^0.5 / amax_w^0.5（SmoothQuant 几何式） |
| 不动点 s ← F(s) | `fp_smooth`：F = outlier 通道上的坐标最优响应（候选 {×0.9, ×1.1}），一次完整扫描 = 一次 F 映射，迭代至收敛 |

## 实测结果（2026-12-05，Qwen3-0.6B，W8A8，top-256 outlier 通道）

| 层 | naive | fp-smooth | 改善 |
|---|---|---|---|
| L0 | 0.9630% | 0.9130% | **5.2%** |
| L1 | 0.9235% | 0.9182% | 0.6% |
| L2 | 0.8694% | 0.8654% | 0.5% |
| L3 | 0.8372% | 0.8372% | 0.0% |
| **平均** | | | **1.6%** |

方向与论文一致（联合精修不劣于且通常优于逐通道独立确定）；改善幅度受 8-bit 量化
误差下限（<1%）限制——论文报告的是低比特（≤4bit）DiT 场景，耦合效应更强。
注意 L0（输入层，outlier 最显著）改善最大，与论文"平滑主要作用于 outlier 通道"一致。

## 与全文实现的差异（诚实声明）

- 论文不动点 F 有解析形式（全文式(6)-(9) 附近），demo 用坐标下降数值近似 F
  （CPU 可跑的通用形式）；候选步长 {0.9, 1.1}、top-256 outlier 通道、权重取前 512
  输出行——均为预算受限的演示配置，完整实现应对全部通道。
- 论文场景为 DiT 激活平滑（per-channel 激活量化假设），demo 迁移到 LLM q_proj 的
  W8A8（per-token 激活 × 组权重）验证耦合存在性——迁移本身即是 tech_analysis.md
  "学术启发 3"提议的实验。
- 校准仅 43 token。

## 文件

- `demo.py`：量化原语 + Smoother（试更新/提交/回滚）+ fp_smooth 不动点迭代 + 对比评测
