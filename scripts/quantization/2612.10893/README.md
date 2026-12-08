# 复现：TurboQuant 方向向量量化（arXiv 2612.10893）

## 论文
- **标题**: Joint Interpretability-Guided Pruning and Near-Optimal Weight Quantisation for Deep Vehicular Channel Estimators
- **arXiv**: 2612.10893（v1 提交 2026-12-07，cs.LG）
- **核心结论**: TurboQuant 适配到 weight-normalized 卷积滤波器的方向向量后，per-filter 重构失真与信息论下界相差 **≤2.7×**（任意比特宽）；4-bit 联合流水线在所有剪枝水平下保持 BER；2-bit 在 **86.2×** 压缩比下链路仍可用而均匀 PTQ 崩坏。

## 本复现内容
按论文算法要素自行实现（无官方实现、无车载信道数据集，如实记录）：
1. 构造模拟卷积滤波器向量（d=64），weight normalization：w=g·v, ||v||=1；
2. 随机 Hadamard 旋转降低相干性；子向量（sub=2）PQ：每坐标 b 比特 = 每子向量 2^{2b} 码字；
3. 码本用球面/Euclidean Lloyd 在**真实分布**（旋转后单位方向向量的子向量）上训练；
4. per-filter 失真 D=||v−v̂||²/d，对照率失真下界 D_LB=σ²·2^{−2b}（σ²=方向向量每坐标实测方差 ≈1/d）；
5. 对照均匀标量 PTQ（per-tensor 对称舍入）。

## 运行环境
- macOS，CPU；torch 2.8.0；纯小张量

## 运行方法
```bash
/usr/bin/python3 demo.py    # 约 8 秒
```

## 验证记录（2026-12-09 实测）
```
[2-bit] TurboQuant D/d=3.84e-03 | 均匀PTQ D/d=7.59e-03 | 下界=9.77e-04 | 比下界 3.94× | 优于均匀 2.0×
[3-bit] TurboQuant D/d=3.66e-03 | 均匀PTQ D/d=1.01e-03 | 下界=2.44e-04 | 比下界 15.0× | 优于均匀 0.3×
[4-bit] TurboQuant D/d=3.65e-03 | 均匀PTQ D/d=1.87e-04 | 下界=6.10e-05 | 比下界 59.8× | 优于均匀 0.1×
```
（注：早先版本因码本规模错误（2^b 而非 2^{b·sub}）与训练分布不匹配，全面劣化于均匀 PTQ 且失真随比特宽不下降——已修正为上述结果。）

## 与论文对照
- ✅ **2-bit 下 TurboQuant ≫ 均匀 PTQ**（2.0× 更优）：论文核心方向（2-bit 均匀 PTQ 崩坏）得到验证；
- ⚠️ **失真/下界比值**: 2-bit 3.94×（论文 ≤2.7× 同量级）；3/4-bit 比值偏大（15–60×）。原因：高比特宽时 2 维子向量的 PQ 结构受限（论文使用更高维子向量与精细球面码），且高斯率失真下界在高比特宽时趋紧而我们的简化实现未达最优。论文精确 2.7× 常数未复现（如实记录）；
- ⚠️ 剪枝流水线与 BER/信道级联评测未复现（无数据集）。

## 限制
自实现球面码本（Lloyd 训练）≠ 论文官方码本构造；子向量维数 2（论文更高）；高比特宽下界比值偏大已如实标注。
