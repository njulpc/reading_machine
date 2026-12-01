# 深度技术分析：Exceeding Structural Pruning for Diffusion Transformers without Training

- **arXiv ID**：2611.40797
- **论文标题**：Exceeding Structural Pruning for Diffusion Transformers without Training
- **作者**：Zhang, Peizhen, Wu, Ziang, Li, Yang 等 6 人
- **领域分类**：pruning（剪枝/稀疏）
- **v1 提交时间**：2026-11-30 09:45:53 UTC，即北京时间 2026-11-30 17:45:53
- **证据范围**：arXiv 摘要页与官方 HTML 全文
- **原文链接**：https://arxiv.org/abs/2611.40797

## 1. 核心速览

- **研究主题**：无训练扩散 Transformer 结构剪枝 XSP。
- **一句话总结**：XSP 用低秩 AdaLN、动态规划确定 FFN 架构和局部最小二乘恢复，在 50% 剪枝下无需梯度恢复训练。

## 2. 研究背景与动机 (Background & Motivation)

剪枝与稀疏化通过删除冗余权重、token 或注意力连接来减少参数量与计算量。非结构化稀疏压缩率高但硬件加速困难，结构化稀疏部署友好但粒度受限；如何在不重训练或低成本校准的前提下找到真正冗余的结构，并在目标延迟/精度约束下验证收益，是该方向长期存在的问题。

本文聚焦的具体问题是：无训练扩散 Transformer 结构剪枝 XSP。论文在摘要中给出的动机原文为：「Modern generative models are getting better, which is normally accompanied by parameter up-scaling that gradually increases the deployment difficulty. Structural pruning is an effective solution to mitigate this issue but it often requires costly post-pruning recovery training (distillation or even further fine-tuning). …」（arXiv 摘要原文）。围绕这一问题，本文的方法设计与实验论证见第 3、4 节。

## 3. 核心方法与创新点 (Methodology & Innovations)

1. 低秩近似使 AdaLN 参数减少 98.2%
2. 动态规划为不同 FFN 选择异构剪枝结构
3. 对剪枝 attention head 与 FFN 做 local least-squares reconstruction
4. 避免常规 distillation/finetuning 恢复训练
5. 在 Qwen-Image 1.0 与 MiniMax-H3-Image 33B 上评估

## 4. 实验设计与结果 (Experiments & Results)

- 最高 50% pruning ratio 下达到最竞争力结果
- Qwen-Image 剪枝任务在五个 benchmark 中三个排名第一
- MiniMax-H3-Image 33B 得到 50% 剪枝的 16B 模型，benchmark 上质量下降可忽略

## 5. 局限性与未来展望 (Limitations & Future Work)

- 局部最小二乘恢复是近似，更高剪枝率可能失效
- 异构结构需要推理引擎支持
- 主要验证图像扩散 Transformer，不覆盖文本 LLM

## 6. 学术启发 (Takeaways for My Research)

- 恢复训练不一定必须走完整梯度 finetuning
- AdaLN 这类条件模块可能是高压缩收益来源
- 结构化剪枝和轻量解析恢复可显著降低后处理成本
