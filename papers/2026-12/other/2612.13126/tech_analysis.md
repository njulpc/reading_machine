# V-Socrate: Socratic Multi-Agent Keyframe Selection for Long Video Understanding

- **arXiv ID**: 2612.13126
- **提交日期**: 2026-12-08（v1，abs 页 Submission history）
- **主分类**: cs.CV
- **分析日期**: 2026-12-11
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 长视频理解的训练-free 关键帧选择：探索-验证解耦的多智能体框架。
- **一句话总结**: V-Socrate：苏格拉底式两段选帧，用更少帧拿到更高分，是训练-free 长视频压缩的实用范式。

## 方法要点

1. Phase I：选择智能体直接探索原始视频并提出候选帧 ID；Phase II：独立的 Reflector 智能体全分辨率检视对应帧，给出定向反馈再探索或确认集合。
2. 与证据获取/回答解耦，不依赖专有 LLM 作选择器，开源可复现。
3. 时长感知（duration-aware），面向小时级视频问答。

## 关键结果与一句话评价

Qwen3-L-8B 上 LongVideoBench 达 66.19，比最强帧选择基线高 3.21 分且比 Uniform 少用 12.5% 帧；Video-MME 达 67.22，比 Uniform 高 1.33 分（1800 道中长视频题）。

一句话评价：V-Socrate：苏格拉底式两段选帧，用更少帧拿到更高分，是训练-free 长视频压缩的实用范式。
