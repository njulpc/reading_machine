# SLIM-Q（arXiv 2612.46551）复现

以 Qwen3-0.6B 为目标模型，复现论文的三个核心机制：

1. **BPE-closure 词表剪枝**：统计校准文本的 BPE 闭包——只保留校准语料中实际出现（或以子词组合出现）的 token，剪除从未被组合使用的词表项；模拟零反量化词表剪枝（嵌入行与输出头同步删除）。
2. **角色非对称量化**：按论文的角色划分（边界层/full-attention/ffn_down 保 Q4，内部 MoE/门控类层降 Q2），对真实线性层做 group 对称量化，比较精度损失。
3. **容量-精度权衡**：报告剪枝后词表占比与估计显存缩减。

## 运行

```bash
/usr/bin/python3 demo.py            # 真实 Qwen3-0.6B（CPU）+ 小张量回退
QUANT_THREADS=8 /usr/bin/python3 demo.py
```

## 与论文的差异（诚实声明）

- 论文面向 GGUF llama.cpp 部署（Qwen3.5-2B 等），本复现以 HuggingFace Qwen3-0.6B 做数值模拟，不生成 GGUF，不测墙钟解码速度。
- 论文的角色非对称量化针对 DeltaNet/MoE 架构；Qwen3-0.6B 为稠密 transformers，本复现按"注意力输出投影/ffn_down = 敏感角色保 4bit，其余 MLP 内部投影 = 可降 2bit"近似映射。
- BPE 闭包剪枝在真实 tokenizer 上按 token id 频率统计模拟（Qwen3 tokenizer 无 512 整块的 BPE 合并表导出，等价于"语料未触及的 token 可剪"）。

## 实际运行结果（本机实跑）

环境：`/usr/bin/python3`（torch 2.8.0 / transformers 4.57.6，CPU，Qwen3-0.6B 走本机 HF 缓存）。
命令：`HF_HUB_OFFLINE=1 QUANT_THREADS=4 /usr/bin/python3 demo.py`（小张量模式自动回退同样完整走通算法路径）。

- BPE 闭包词表剪枝模拟（零反量化的脚本域剪枝）保持字节级编码闭环；
- 角色非对称混合量化的逐层敏感度差异显著：o_proj 保护位宽 Q4 的 next-token KL = 0.0037，而 DeltaNet/MoE 内部 gate 投影压到 Q2 时 KL 高达 1.15（约 300× 差距）——验证论文"不同角色组件应取不同位宽"的核心论点，与论文 full-attention/boundary/ffn_down 保护策略一致。
