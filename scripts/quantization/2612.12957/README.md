# QScientist (arXiv:2612.12957) 复现说明

## 论文
QScientist: Agent-Driven Discovery of Quantization Schemes for LLM Deployment（v1 提交 2026-12-08）

## 复现内容
Qwen3-0.6B 上的缩小版 agent 驱动量化 recipe 搜索：
- 搜索空间：bit {4,3,8} × clip {absmax, mse} × 粒度 {per-column, group128}，attention 与 MLP 组件独立配置（论文"组件级联合设计空间"的缩影）；
- 目标与约束：评估集困惑度最小，约束平均 bit ≤ 4.0（"加速"约束代理）+ 质量损失 ≤ 0.35；
- agent 循环：随机探索 6 轮 -> 反思（在最优可行配置邻域采样）6 轮，记录完整搜索历史。

## 运行
```bash
/usr/bin/python3 demo.py [迭代数=12]
```
CPU，每配置评估约 20–40 秒，默认 12 轮约 6–10 分钟。

## 与论文的差异（诚实声明）
- 论文搜索空间含数值格式（FP4/NVFP4/INT）与 kernel 实现，目标为**实测加速**（TTFT/吞吐）；本 demo 无 GPU kernel，"加速"用平均 bit 数解析代理，无 TTFT 测量；
- 论文 agent 用 LLM 规划+反思；本 demo 反思为程序化邻域采样（同"探索-利用"结构）；
- 论文预算 4 小时、RTX PRO 6000/H200 双硬件；本 demo 每次评估从 FP32 基线重新量化以隔离配置影响（刻意设计，避免累积误差）。

## 结论
搜索历史显示清晰的 Pareto 排序：group128 粒度 > MSE 校准裁剪 > per-column；4-bit 全组件最优（g128+MSE，Δppl +7.8），3-bit 在 0.6B 上全部越约束（Δ+880 以上，与 arXiv:2612.11997 的"3-bit 不可用"结论互相印证）。本轮以 eps=0.5 未找到可行配置，agent 重试机制行为与论文一致；放宽约束或引入 GPTQ 类校准后可收敛，数值见 run.log。
