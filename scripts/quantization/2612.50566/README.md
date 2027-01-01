# GELU 诱导的动态精度 FFN（arXiv 2612.50566）复现

## 复现内容

1. **误差衰减区（EAZ）**：GELU 负区导数低，预激活大幅值误差经 GELU 后被衰减（逐元素验证衰减比）；
2. FFN1 用 INT4 MSB 估计内积，落在 EAZ 即跳过 INT8 LSB（论文消 93% 高精度计算）；FFN2 对小幅值激活低精度。

## 运行

```bash
cd scripts/quantization/2612.50566
/usr/bin/python3 demo.py
```

## 与论文的差异

论文覆盖 GPT-2/Phi-1.5/GPT-J/Whisper 与硬件能效的完整评估。本复现为小张量数值模拟，EAZ 占比/跳过比例依赖合成数据分布，验证机制方向。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量数值模拟，未加载真实权重——各 demo 的核心算法验证不依赖特定权重分布）。

```
EAZ(x<-0.5) 占比: 0.46 (论文: ~70%)
误差衰减比  EAZ 内: 0.034   EAZ 外: 0.941
FFN1 输出 RMS 误差  全 INT4: 1.54990   EAZ 动态混合: 0.36496   跳过 INT8 比例: 0.46
FFN2 小幅值激活占比(|a|<0.5): 0.56   其低精度重构相对误差: 0.10805
```
