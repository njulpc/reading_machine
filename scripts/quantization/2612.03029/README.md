# 复现：arXiv:2612.03029 Local Affine Quantization for KV Caches

## 论文方法
有偏注意力架构中，rotary key-projection 的 bias 使 K 缓存存在**持久通道偏置**，占用共享量化
范围；该偏置在精确 softmax 中会抵消，但量化舍入使其变成随位置变化的误差。LAQ 的修复
（centring）：量化前减去固定偏置、反量化后加回。论文在 Qwen2.5 上报告 4-bit 下严重退化
"几乎全部恢复"，2-bit 时 token 分组优于 channel 分组。

## 本 demo 实现（demo.py）
- 用 Qwen3-0.6B 真实 K/V 缓存做受控注意力实验：K 按 channel-group 做 4-bit 非对称量化
  （KIVI 式）vs LAQ centring（减通道中心 → 量化残差 → 加回）；
- 2-bit 扩展：channel-group vs token-group（均带 centring）；
- 指标：注意力 logit 相对误差与注意力输出相对误差（对应论文 attention divergence 局部分析）。

## 运行
```bash
python demo.py   # CPU，约 1-2 分钟
```

## 环境
`/usr/bin/python3`（macOS 系统 Python 3.9），torch 2.8.0，transformers 4.57.6；
依赖共享工具 `../_common/qd_utils.py`（已实际加载 HuggingFace 的 Qwen/Qwen3-0.6B）。

## 实跑结果（2026-12-04，CPU）
4-bit 注意力 logit 误差（baseline -> LAQ）：
L0 0.0528→0.0216，L1 0.0411→0.0244，L2 0.0452→0.0214，L3 0.0384→0.0247 ——
**4 层全部显著下降，复现 centring 修复机制**。

2-bit：本模型 channel-group（0.1163/0.1278/0.0995/0.1200）优于 token-group
（0.1514/0.1492/0.1653/0.1478），与论文 Qwen2.5-1.5B 结论**相反**；论文自身强调最优
分组随模型/层而异，本结果与之一致。

## 限制
- 受控单层注意力而非端到端生成质量（论文评测 perplexity/长上下文，本 demo 只复现机制）；
- 中心用经验均值近似论文的 k_proj bias（Qwen3 该 bias 数值上接近 0 时退化为经验估计）。
