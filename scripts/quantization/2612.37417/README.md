# 复现：2PTC: Two-pass Trajectory Calibration for Post-training Quantization（2612.37417）

## 论文方法
发现 GPTQ/LDLQ 码本拟合在静态权重上、而引擎实际舍入被补偿偏移的"轨迹"值；两遍：记录轨迹→轨迹上重拟合码本→重跑引擎；推理/存储零变化。

## 本目录实现
完整 GPTQ 引擎（Cholesky 逆 Hessian + 逐列舍入 + 列补偿，可记录轨迹）；逐行码本 = 16 候选裁剪率网格搜索的逐行缩放；W3/W2 三配置对照（RTN+静态 / GPTQ+静态 / GPTQ+轨迹=2PTC）。

## 运行方式
```bash
/usr/bin/python3 demo.py
```
环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6），模型 Qwen/Qwen3-0.6B（HF 缓存）。所有量化为假量化（数值被真实约束到量化网格上再参与计算），与 packed-int kernel 数值等价。

## 实际运行结果
FP32 基准困惑度 = 34.4876（内置 8 条评估短文本）
- 机制核验通过：GPTQ 轨迹相对静态权重偏移 W3=0.22、W2=0.56——引擎确实在舍入"错的值"，论文观察成立
- W3：GPTQ+静态码本 PPL 36.42 显著优于 RTN 38.91——补偿有效
- 诚实负面：缩放型码本表达能力太弱，轨迹重拟合未带来增益（36.51 vs 36.42）——论文增益依赖 learned codebook 的表达力，README 明确此边界

## 复现限制（诚实声明）
码本简化为逐行缩放（论文为学习码本）；前 6 层、8 条校准文本；未实现 LDLQ 与 QEP 层间校正。

原始输出见 `run.log`，结构化结果见 `results.json`。
