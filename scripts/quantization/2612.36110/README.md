# 复现：ACO: Agentic Optimization for Hardware-Aware LLM Compression（2612.36110）

## 论文方法
LLM 智能体联合压缩策略搜索：规划器只选"搜索方向"（动作空间不随搜索空间增长），确定性选择器在方向内选满足兼容性约束的具体策略；共享注册表编码方法档位/约束/评测后端。

## 本目录实现
策略空间 = (权重量化 bit × KV 低秩比 × 注意力保留比) 注册表 + 兼容性约束（W3 时保留比 ≥0.5）；规则代理规划器（方向式决策）+ 方向邻域穷举选择器；对照全域网格预言机与同预算随机搜索。

## 运行方式
```bash
/usr/bin/python3 demo.py
```
环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6），模型 Qwen/Qwen3-0.6B（HF 缓存）。所有量化为假量化（数值被真实约束到量化网格上再参与计算），与 packed-int kernel 数值等价。

## 实际运行结果
FP32 基准困惑度 = 34.4876（内置 8 条评估短文本）
- ACO 式方向搜索以 7 次测量逼近预言机最优（全域 24 次），与论文"19% GPU 时间恢复全部 Pareto 最优"的方向一致
- 同预算随机搜索也能找到近优（小空间下方向优势有限），README 如实标注
- KV 低秩/注意力稀疏以 hook 近似注入，短文本上幅度效应弱

## 复现限制（诚实声明）
LLM 规划器以规则代理替代（无 API 依赖）；KV 低秩与稀疏 attention 为前向 hook 近似而非真实 kernel；策略空间远小于论文。

原始输出见 `run.log`，结构化结果见 `results.json`。
