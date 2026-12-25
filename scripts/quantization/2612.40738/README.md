# 复现 arXiv:2612.40738 — MacroFit：面向 MXFP4 的硬件高效宏观缩放

## 论文核心主张

MXFP4 的 E8M0 组尺度被限制为 2 的幂；MBS 选每行共享宏观因子最小化**权重重建误差**，
但论文证明权重重建误差不能决定输出质量（MBS 权重 QSNR 更好、输出 QSNR 更差，
Qwen3-8B 全部 252 层）。
- **MacroFit**：用量化校准激活的**稠密经验 Hessian** H=X^T X 对 16 个候选因子按
  权重诱导输出误差 Δw H Δw^T 打分（行共享使搜索与行宽无关）；
- W4A4 主结果：Qwen3-8B PPL 13.82(MBS)→**13.31**(MacroFit)，
  Gemma-4-12B 12.39→**10.93**；vLLM@MI355X 每行缩放仅损 **0.44%** 吞吐。

## 复现内容

`demo.py` 在 Qwen3-0.6B（CPU）完整实现该选择算法：

1. **MXFP4 假量化原语**：32 组 E8M0 幂次尺度 + E2M1 数值网格（数值等价 packed kernel）；
2. **机制验证（采样 6 层 × q/o/gate/down 24 个投影）**：每行 16 候选分别按
   权重 SSE / diag(H) / Block-128(H) / 真实校准输出 SSE 打分——检验
   "权重最优 ≠ 输出最优"与 Block-128 对真实输出的逼近度；
3. **端到端**：全部 196 个线性层分别施加 RTN / MBS / MacroFit-diag / MacroFit-block128
   因子，报告采样层输出 NMSE 与全模型困惑度（含 fp32 基线）。

## 运行

```bash
/usr/bin/python3 demo.py    # 约 80s（CPU）
```

依赖：torch 2.8.0 + transformers 4.57.6（CPU），Qwen3-0.6B 权重已在 HF 缓存。

## 结果与论文对照

| 量 | 论文值 | 本复现 | 评价 |
|---|---|---|---|
| 输出质量排序 | MacroFit > MBS（Block-128） | 采样层 NMSE：block128 **0.008041** < diag 0.008152 < RTN 0.008218 ≈ MBS 0.008216 | **层级别排序复现**（block128 最优） |
| 端到端 PPL | Qwen3-8B 13.82→13.31（MBS→MacroFit，−3.7%） | ppl：RTN 44.08 / MBS 44.19 / **MacroFit-block128 46.81** / fp32 33.82 | **未复现**：0.6B 上偏离因子的行（7.3%）全模型 ppl 反而劣化 6% |
| 吞吐损失 0.44% | 是 | 未测（需 vLLM+MI355X） | 超出本机范围 |
| 行因子改变比例 | —（论文未列） | MBS 0.0% / diag 2.2% / block128 7.3% | 本 demo 补充观察 |

## 结论（如实）

- **部分复现，含诚实负面**：层级别机制方向复现（Block-128 MacroFit 的采样层输出 NMSE
  最优，符合论文"打分应含跨组误差项"的主张）；但端到端全模型 ppl 上，
  由 4 条短句校准 Hessian 选出的偏离因子在小模型上泛化失败（46.81 vs RTN 44.08）；
- 与论文不矛盾的解释：论文增益出现在 8B/12B/35B 且用量化激活构建 H（W4A4 设定），
  本复现为 0.6B + fp32 校准激活 + 极小校准集，机制可headroom（仅 7.3% 行改变、
  NMSE 差 ~2%）远小于论文模型；行级最优因子与真实输出最优因子的一致率在 0.6B 上
  权重准则达 100%（论文在 8B 上系统失真）——说明该机制的显著性是模型规模相关的；
- 未复现项：W4A4（激活量化）、量化激活 Hessian、dense Hessian 完整打分（用 Block-128
  近似，论文 Table 5 表明 Block-128 与 Dense 差距 17.79% SSE 之外的剩余部分）、
  Even-Rounded E8M0 基线、vLLM kernel；
- 证据边界：基于论文 v1 官方 HTML 全文；附录 B/C 正文未在抓取文本中完整呈现，
  相关细节以正文引用为准。

结果存于 `results.json`，完整命令输出存于 `run.log`。
