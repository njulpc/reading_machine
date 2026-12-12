# Mid-Layer Speech Alignment: From 2.4-Second Closed-Form Ridge to Local Full-Duplex Tool-Using Voice Agents

- **arXiv ID**: 2612.14970
- **提交日期**: 2026-12-09（v1，abs 页 Submission history）
- **主分类**: cs.SD
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 冻结 4-bit LLM 的中层语音对齐（Ridge+KL 蒸馏）
- **一句话总结**: 中层语音对齐：冻结 4-bit LLM 中层注入+Ridge+KL 蒸馏，2 美元成本造本地全双工语音智能体。

## 方法要点

1. 中层注入：L=0 处闭式 Ridge 失败（嵌入是离散查找表，QA 仅 6.7–23.3%），而 L=3 处 2.42 秒即达 76.7% 口语 QA，超 30 epoch L=0 MLP +66.7 pp。
2. 46MB 桥接：冻结 L=3 Ridge 外裹 17.68M 参数 12.5Hz Conv+Transformer 桥，用文本教师 Logit KL 蒸馏端到端训练。

## 关键结果与一句话评价

4 个冻结 4-bit LLM 上验证；纯 LibriSpeech 有声书（0 TTS）73.3% QA、80.0% Word F1，+10dB 粉噪 0.0 pp 掉点；端到端蒸馏成本低于 2 美元。

一句话评价：中层语音对齐：冻结 4-bit LLM 中层注入+Ridge+KL 蒸馏，2 美元成本造本地全双工语音智能体。
