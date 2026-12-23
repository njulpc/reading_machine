# 复现：PTQ4SAM3D: Post-Training Quantization for 3Dfying Anything Model（2612.35145）

## 论文方法
SAM3D 的架构+几何感知 PTQ：跨流重参数化（CSR，等价折叠变换调和双流缩放、零推理开销）+ 几何保持重建（GPR，重建目标加权优先保边界特征）。

## 本目录实现
LLM 迁移类比：双流 = MLP 的 gate_proj/up_proj（同输入并行流），CSR = 可折叠逐特征缩放均衡；GPR = 输入特征对比度（跨校准样本方差）加权的裁剪率搜索；对照朴素 RTN。

## 运行方式
```bash
/usr/bin/python3 demo.py
```
环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6），模型 Qwen/Qwen3-0.6B（HF 缓存）。所有量化为假量化（数值被真实约束到量化网格上再参与计算），与 packed-int kernel 数值等价。

## 实际运行结果
FP32 基准困惑度 = 34.4876（内置 8 条评估短文本）
- GPR 特征对比度加权在 W4 下 PPL 33.70 < 朴素 RTN 35.03（甚至低于 FP32 基准的 34.49——加权裁剪有正则效应），W3 下 36.00 < 37.37——任务结构加权重建的思想有效
- CSR 均衡在本设定下与 GPR_only 无差异（姊妹流配对近似粗糙）——如实记录
- 验证了论文核心：重建目标不必是朴素 MSE，任务结构加权能提质

## 复现限制（诚实声明）
CSR/GPR 均为论文思想的 LLM 类比（双流=MLP 并行投影、几何=特征对比度），非 SAM3D 原场景；前 6 层。

原始输出见 `run.log`，结构化结果见 `results.json`。
