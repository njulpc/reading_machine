# Scaling Looped Language Models: Regularization and Efficiency in Depth

- **arXiv ID**: 2612.13385
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.CL（700B 循环 MoE / 自正则化与 token 效率）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 把循环（looping）从受控小实验扩展到 700B 参数 MoE（HySparse2 架构），在 agentic 轨迹上微调比较三圈方案与未循环/深度升级（upcycling）基线。
- **一句话总结**: 最优的 expert-tied loop（两圈只共享 expert，称 MiMiMo）只增 0.74% 参数，却取得最低验证与留出损失，并在三个 agentic 基准上追平增 38% 参数的深度升级；循环是自正则化的——重复 8 次以内的轨迹上训练损失更高但验证损失低 11%（随重复加剧收益扩大）；token 高效——pass 率高 8.5–20.9pp，每 rollout 生成 token 少 11–36%。

## 方法要点

1. **Expert-tied loop**：两圈间只共享 expert 参数的折中共享方案。
2. **自正则化证据**：更高训练损失 + 更低验证损失 = 对重复数据的过拟合抵抗力，共享权重是正则器。
3. **Token 效率**：同样 pass 的 rollouts 更短——循环模型"想得更少"。

## 关键结果与一句话评价

- 0.74% 参数追平 +38% 参数的深度升级；验证损失 −11%（重复数据）；token −11~36%、pass +8.5~20.9pp。
- **一句话评价**：循环参数共享在 700B 规模成立且自带正则化，是参数/深度解耦最有力的工业级证据；与 12433（冻结 KV 表达力边界）并读可划定循环架构部署的设计空间。
