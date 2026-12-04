# JPT-Pruner: Joint Patch-Token Pruning for Vision-Language-Action Models

> arXiv: 2612.05108 ｜ v1: 2026-12-03 ｜ 主分类: cs.CV ｜ 证据边界: 基于摘要与 abs 页，未精读全文。

## 核心速览

- **研究主题**：视觉-语言-动作（VLA）模型的视觉剪枝位置权衡——在视觉编码器（VE）前剪 patch 能省编码算力但有信息损失，在 LLM 前剪 token 保任务性能但 VE 开销不减。
- **一句话总结**：JPT-Pruner 提出免训练框架，用上一观测帧的 LLM 注意力图通过帧间视觉匹配预测当前帧的 patch/token 重要性，在 VE 前与 LLM 前以独立预算联合剪枝，无需额外全 token 推理；π_0.5 上 token-only 模式省 51.73% 平均 FLOPs 而成功率仅降 0.02 个百分点。

## 研究背景与动机 (Background & Motivation)

VLA 模型（如 π_0.5、OpenVLA-OFT）的推理瓶颈在视觉侧：高分辨率图像经 VE 编码成大量 token。已有剪枝方法只做单点剪枝：VE 前剪 patch（省 VE 算力、但信息损失大）或 LLM 前剪 token（任务性能好、但 VE 算力原封不动）。机器人操作是流式场景——相邻观测帧高度相关，上一帧的注意力分布是预测当前帧重要性的免费信号。现有方法没有利用这种跨观测时序信号，也没有在"两个剪枝点+独立预算"下做联合优化。

## 核心方法与创新点 (Methodology & Innovations)

1. **双点联合剪枝框架**：VE 前的 patch 剪枝与 LLM 前的 token 剪枝共用一套重要性预测，但使用**独立保留预算**；不修改 VLA 架构、免训练。
2. **跨观测视觉匹配**：用上一观测的 LLM attention maps 预测当前观测的 patch/token 重要性图——利用机器人视频流的时序冗余，无需为算重要性而跑额外的全 token 前向。
3. **三种工作模式**：token-only（最省平均 FLOPs）、patch-only（VE 成本最低）、joint（VE 成本近减半），可按部署场景选择。
4. **跨模型与真实平台验证**：在 OpenVLA-OFT 与真实机器人平台上验证泛用性；代码承诺公开。

## 实验设计与结果 (Experiments & Results)

- **设置**：四个 LIBERO 套件 + π_0.5；补充 OpenVLA-OFT 与真实机器人平台评测；指标为成功率（SR）与每回合平均 FLOPs。
- **关键数字**：
  - token-only：平均 FLOPs 节省 **51.73%**，SR 仅降 **0.02** 个百分点；
  - patch-only：取得最低 VE 成本；
  - joint：VE 成本接近减半（nearly halves），SR 降 **0.40** 个百分点；
  - 延迟实测确认全管线加速。

## 局限性与未来展望 (Limitations & Future Work)

- 重要性预测依赖相邻帧的视觉匹配质量：场景剧烈变化（镜头切换、光照突变）时跨帧信号的可靠性会下降。
- 摘要不报告剪枝率-精度完整曲线，无法判断预算-收益的帕累托形态；LLM 侧 KV cache 开销未纳入。
- 免训练意味着重要性估计完全依赖注意力启发式，对注意力 sinks/大物体偏置未做校正分析。

## 学术启发 (Takeaways for My Research)

1. **"两个剪枝点 × 独立预算"的联合优化视角**可推广到任何多阶段编码管线（如文档 VLM 的 page→region→token），把"在哪剪"从架构问题变成预算分配问题。
2. **跨帧注意力复用**是流式场景下免费的 token 重要性先验，对视频 KV cache 压缩有直接借鉴意义——与昨日分支的 AutoCache（prefix 复用）思想同源，但用在重要性预测侧。
3. 对 Qwen3 类纯文本模型的启发：跨请求/跨轮次的注意力图复用可用于投机式 token 丢弃策略。
