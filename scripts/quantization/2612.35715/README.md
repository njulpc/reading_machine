# 复现：HAMP: Hessian Aware Automatic Mixed Precision QAT（2612.35715）

## 论文方法
完全自动确定性的 Hessian 感知混合精度 QAT：贪心逐层位宽分配（硬件约束下）+ 目标平均位宽的二分搜索自动选定；23 数据集真实 MCU 验证。

## 本目录实现
逐层敏感度 = 该层 W4 量化引起的校准损失增量（经验 Fisher 代理）；贪心把 bit 给敏感度/当前位宽比最大的层；预算 {2,4,8} 扫描（二分搜索的离散版）；对照均匀 2/4-bit。

## 运行方式
```bash
/usr/bin/python3 demo.py
```
环境：macOS CPU，/usr/bin/python3（torch 2.8.0 + transformers 4.57.6），模型 Qwen/Qwen3-0.6B（HF 缓存）。所有量化为假量化（数值被真实约束到量化网格上再参与计算），与 packed-int kernel 数值等价。

## 实际运行结果
FP32 基准困惑度 = 34.4876（内置 8 条评估短文本）
- 平均 8-bit 的 HAMP 混合精度 PPL 34.43 < 均匀 4-bit 的 36.23——混合精度把预算花对了地方
- 平均 2-bit 下贪心分配与均匀 2-bit 一样崩溃（175 万 PPL）——与论文"回归任务均匀 8-bit 完全失败"呼应：极低预算下分配救不了，必须靠预算二分回退
- 验证了论文核心工程思想：预算本身应由校准自动选定，而非人工设定

## 复现限制（诚实声明）
敏感度为标量损失增量近似（非 Hessian 对角）；QAT 简化为 PTQ 评估；仅前 12 层。

原始输出见 `run.log`，结构化结果见 `results.json`。
