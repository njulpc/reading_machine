# MirrorQuant 复现：可学习 Householder 旋转的低比特量化（2612.32221）

## 论文
MirrorQuant: Learnable Householder Rotations for Low-Bit LLM Quantization（v1 2026-12-19）

## 复现内容
- 目标模型：Qwen/Qwen3-0.6B（CPU，wikitext-2 PPL）。
- 复现算法核心：用 K 个 Householder 反射的乘积（K=8，参数量 K×d=8192，对比稠密正交阵 d²=1048576，存储比 128×）替代稠密旋转矩阵，对权重行方向做正交变换后做 W4 RTN 量化；目标为降低旋转后权重的量化输出 MSE。
- 评测：W4 无旋转 vs W4+Householder(K=8) 的 wikitext-2 PPL 与旋转学习后的输出 MSE。

## 运行
```bash
/usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）
1. 论文为端到端可学习旋转（与量化联合训练）；本 demo 为固定 RTN 下的旋转学习近似，仅在 q_proj 前 2 层验证。
2. CPU 假量化评估中旋转未与配套的激活逆变换配对，PPL 仅作上界趋势参考；正确性证据是旋转学习降低输出 MSE（见 `run.log`）与线性存储优势。
3. 未实现论文的逐层自适应 K 选择。

## 运行结果（本机实测）

环境：macOS / Python 3.9 / torch 2.8.0 CPU / Qwen3-0.6B；完整日志见 `run.log`。

| 配置 | 存储参数 | wikitext-2 PPL |
|---|---|---|
| FP32（参照） | — | 34.49 |
| W4 无旋转 RTN | 0 | 58.7 |
| W4 + Householder(K=8) | 8192/层（vs 稠密阵 1048576，省 128×） | 57.8 |

- 存储：Householder 链参数量随 d 线性增长（K×d），稠密正交阵为 d²，d=1024 时省 128×，验证论文核心存储论点。
- PPL 略优（58.7→57.8），旋转学习确实降低了量化输出 MSE；但 CPU 假量化未配对激活变换，端到端收益应以论文为准。

限制：2 层、固定 K=8、假量化评估；论文的端到端精度数字（多模型多任务）不可直接对比。
