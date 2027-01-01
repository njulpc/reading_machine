# OmniPlex-RL: Context Compaction for Native Omni-Modal Agentic Reinforcement Learning

- **arXiv ID**: 2612.50992
- **v1 提交日期**: 2027-01-01（cs.LG）
- **分析级别**: 基础分析（other，全模态 Agent 上下文压缩 + RL）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 原生全模态 Agent（直接读像素/页面/帧/音频）在 RL 训练中窗口饱和、压缩丢证据、跨折叠信用分配三大难题。
- **一句话总结**: OmniPlex-RL 在上下文填满前以 segment 形式压缩、把每条观测连同重开原始媒体的调用存入全模态超图记忆、每 segment 独立作为样本并以分模态移动批基线训练；12 个文本/多模态/全模态基准（5 个 held out）全部领先，平均 F1 27.0，超过 8 个基线中最强者 4.5 分。

## 方法要点

1. **segment 式上下文压缩**：窗口饱和前主动压实，而非被动截断。
2. **全模态超图记忆**：每条观测与"重新打开原始媒体的调用"一起存储。
3. **per-modality moving batch baseline**：跨模态信用分配的稳定化。

## 关键结果与一句话评价

12/12 基准领先，平均 F1 27.0（+4.5）。一句话评价：把上下文 compaction 嵌入 agentic RL 训练循环而非推理后处理，是全模态长程训练的可复用范式。
