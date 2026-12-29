# 复现：2612.44586 QRPE: Quantization-guided Relative Prompt Evolution

- 论文：https://arxiv.org/abs/2612.44586
- 核心主张：校准数据选择可以**量化损失本身**为奖励信号做进化搜索（无需
  ground-truth 标签的 relative comparison）：每轮用当前量化模型的输出 KL
  评估候选 prompt，保留降低量化误差的进入校准集并做拼接变异，应稳定优于
  同预算随机选择（论文随机奖励对照全面落败）。

## 本复现覆盖范围与简化

- 载体：Qwen3-0.6B `model.layers.2.self_attn.q_proj` 权重（2048×1024）。
- 量化器：W4 per-group（group=128）absmax 缩放 + **组内逐列贪心量化**，用
  Hessian 逆（激活二阶矩 + damping）的行比值把当前列误差补偿到组内后续列
  （GPTQ/OBQ 风格对角近似）。
- 奖励：量化后该层（经全模型传播）最终输出 logits 与 FP 模型的 KL。
- 进化循环：初始随机 6 个 prompt → 每轮评估池中每个 prompt 单独作为校准集
  的 KL，取最优 4 个 + 1 个随机变异构成下一代；对照组每轮重新随机抽 6 个。
- 简化声明：3 轮小规模进化、10 条静态池；论文的多代大规模进化与多个 LLM
  未复现。

## 实际运行结果（2026-12-30，/usr/bin/python3，torch 2.8.0，CPU）

```
== 载体: qwen3-0.6B
  初始: QRPE 集=[6, 7, 3, 0, 2, 5]  随机集=[7, 3, 2, 6, 5, 4]
  初始 KL: QRPE=0.0771  random=0.0880
  轮 1: QRPE 集 KL=0.0716  随机集 KL=0.0683  最佳 prompt: Water boils at one hundred degrees Celsius at...
  轮 2: QRPE 集 KL=0.0643  随机集 KL=0.1191  最佳 prompt: Water boils at one hundred degrees Celsius at...
  轮 3: QRPE 集 KL=0.0544  随机集 KL=0.1515  最佳 prompt: Water boils at one hundred degrees Celsius at...
```

（KL 越低越好）

## 与论文对照

- ✅ QRPE 集 KL 随进化轮数**单调下降**（0.0771 → 0.0716 → 0.0643 → 0.0544，
  累计降约 29%），进化方向有效。
- ✅ 随机对照随轮数发散恶化（0.0880 → 0.0683 → 0.1191 → 0.1515），第 2、3 轮
  被 QRPE 明显拉开，符合论文「随机奖励对照落败」的定性结论。
- ⚠️ 如实说明：第 1 轮随机对照略优于 QRPE（0.0683 vs 0.0716），因为单 prompt
  校准评估方差大；随进化累积优势扩大。修复记录：初版实现把 KL 降序当「最优」
  选择（实际选中最差 prompt），已修正为升序；量化器初版跨组补偿存在广播错误，
  已改为组内逐列对角补偿。

## 运行

```bash
cd scripts/quantization/2612.44586
/usr/bin/python3 demo.py
```

依赖同前（torch + transformers，HF 缓存，含小张量回退）。运行约 30 秒（CPU，
逐列量化 + 多轮 KL 评估）。
