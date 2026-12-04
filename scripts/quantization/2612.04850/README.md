# CHALICE (arXiv:2612.04850) FP4 量化复现

复现论文《CHALICE: Hardware-Legal Code and Scale Optimization for FP4 Quantization》的算法核心，
目标模型 **Qwen3-0.6B**（CPU，权重已缓存可离线加载）。

## 运行

```bash
python demo.py        # /usr/bin/python3（torch 2.8 + transformers 4.57）
```

依赖：见 `../_common/qd_utils.py`（自动回退随机 tiny transformer，断网也可跑通逻辑）。

## 实现了什么（与论文方法的对应）

| 论文组件 | demo 实现 |
|---|---|
| 硬件合法格式 MXFP4（E2M1 码 + E8M0 块 scale，块=32） | `quant_codes_e2m1` / `round_scale_e8m0`：E2M1 完整 8 级格点、E8M0 = 2^k（k∈[-20,15]），真实格点量化 |
| 硬件合法格式 NVFP4（E2M1 码 + E4M3 块 scale + FP32 全局乘子，块=16） | `round_scale_e4m3`：完整 E4M3 非负格点（含 subnorm、max=448）；全局乘子闭式解 m = ⟨Y,XQᵀ⟩/‖XQᵀ‖² |
| "scale 不能先连续优化再取整"（codes/scales 耦合） | 候选 scale 映射到格点 → 重估码字 → 联合接受（不分离两步） |
| 冻结二次目标（层输出） | L = ‖X(W−Q)ᵀ‖²，Gram 形式 G=XᵀX 一次预计算 |
| 增量验证器（move-support 二次方代价） | 行级解耦 + 块级 Gram：e_j = d_jᵀG_bb d_j，每次评估只算被改块 |
| codes/scales 耦合扫描 → ε-局部最优 | 逐块 × 候选邻域 {×1/2, ×1/√2, ×√2, ×2} 的 per-row 贪心，多轮直至无改进（即声明邻域内收敛） |

## 实测结果（2026-12-05，Qwen3-0.6B，45 token 校准）

- **逐层输出误差（相对 MSE 开方）：CHALICE 在 11/12 个（格式×层）组合上优于 RTN**，
  典型改善 1%–3%；权重 RMSE 略升是预期行为——优化目标是层输出而非权重重建
  （与论文一致）。
- MXFP4 vs NVFP4：NVFP4 的 E4M3 scale 更细，12 组中 11 组输出误差低于 MXFP4
  （体现"scale 表示精度"的收益）。
- 端到端：FP4 全模型对 0.6B 小模型 logits 扰动极大（全量化 KL≈3.7、next-token 一致 0%），
  单层替换 KL≈0.11 时 RTN 与 CHALICE 差异在噪声内。**FP4 端到端可用性是模型规模与
  kernel 问题，论文实验在 Qwen3.5-9B 等 8B+ 模型与专用 FP4 kernel 上完成**；本 demo 的
  结论边界是"逐层输出误差的一致改善"。

## 与全文实现的差异（诚实声明）

- 论文的完整增量验证器以"move support 大小"为复杂度度量，demo 用行级解耦 + 块级
  Gram 达到等价的"只算被改块"效果，但 per-row 贪心 ≠ 论文的耦合指派求解；
  候选邻域为手工声明（×2^±{1/2,1}），论文为 ε-局部最优的声明式邻域。
- 校准仅 45 token（论文用标准 PTQ 校准集）；层数 6（端到端演示 2 层）。
- E8M0 值域截取 2^-20…2^15（实际权重 amax/6 远在该范围内）。

## 文件

- `demo.py`：完整复现（格式层 + CHALICE 优化 + RTN 基线 + 逐层/端到端评测）
