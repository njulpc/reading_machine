# 复现：arXiv:2612.04275 Who Should Share a Scale? (CATR)

## 论文方法
多模态 LLM 的 K 缓存中，视觉 token 与文本 token 幅度分布不均，共享量化 scale 的
token 组合方式决定失真。CATR（Correction-Aware Token Regrouping）：按范数把 K token
重组进共享 scale 的组（correction-aware，减小 clipping+rounding 联合失真），并设计
逐 block 选择规则。

## 本 demo 实现（demo.py）
- 构造**模拟多模态幅度不均**的真实 K 缓存：给 Qwen3-0.6B 的 K 投影输出注入视觉-like
  大幅度脉冲 token，形成 2:1 的幅度比；
- 对比 naive 分组（相邻 token 共享 scale）vs CATR 范数重组分组，做 2/3/4-bit 非对称
  量化，测注意力输出相对误差（论文核心指标对应）。

## 运行
```bash
python demo.py   # CPU，约 5 秒
```

## 环境
`/usr/bin/python3`，torch 2.8.0，transformers 4.57.6；共享工具 `../_common/qd_utils.py`。

## 实跑结果（2026-12-04，CPU）
- INT2 平均注意力输出误差：naive 0.1940 → CATR 0.1503（**−22.5%**）；第 3 层收益最大
  （0.555→0.334），第 0 层略差 —— 存在层间差异；
- 失真-预算扫描（第 2 层）：INT3 下 CATR 改善 41.7%（0.0244→0.0142），INT4 下 6.5%。

## 结论与限制
趋势与论文方向一致：幅度不均场景下重组分组有效，且应按层自适应（论文亦设计了逐 block
选择规则）。受控单层实验 + 合成幅度不均，未覆盖论文真实多模态 benchmark（VL 任务
端到端指标）。
