# LoopExit: Prefill Early Exit with Cache Sharing for Looped Transformers

- **arXiv ID**: 2612.17080
- **提交日期**: 2026-12-11（v1，abs 页 Submission history）
- **主分类**: cs.LG
- **分析日期**: 2026-12-14
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 循环 Transformer 的 prefill 中途退出与 KV 共享，砍 TTFT 与常驻显存。
- **一句话总结**: LoopExit：midpoint 退出+局部窗口+共享 KV，近乎减半的 prefill 成本换来约 2× TTFT 加速，还附赠 1.1–1.4% 的解码 PPL 改善。

## 方法要点

1. 循环 Transformer 用共享层块循环 R 次加深计算，但每个 prompt token 都跑满 R 轮会膨胀 TTFT，且每轮独立 KV cache 限制多轮并发。
2. LoopExit 在不改写 Prelude-Core-Coda 三段骨干、不加参数的前提下：prefill 只让末尾 w 个 token 进入剩余 Core 轮，联合 attend 各层共享的 midpoint KV 与宽 w 的局部窗口；Coda 与 Prelude 逆序配对、只处理末尾位置且不存 KV。
3. 结果：prefill 计算与常驻 KV 近乎减半，解码仍保留全部 R 轮；可无损改造预训练 checkpoint（额外消耗 2%–10% tokens）。

## 关键结果与一句话评价

144M–770M 八轮稠密模型：解码 PPL 比标准循环低 1.1%–1.4%；同等预算下相对同骨干 KV 共享与异构循环编解码基线处于"无损"平衡点。51B KDA 与 69B MLA 循环 MoE 从头训练：四项基准平均分别 +2.78 与 +1.33 点，接近标准循环。GPU 端到端：128K TTFT 加速 1.92×–1.98×，解码近乎持平，固定显存下吞吐更高。

一句话评价：LoopExit：midpoint 退出+局部窗口+共享 KV，近乎减半的 prefill 成本换来约 2× TTFT 加速，还附赠 1.1–1.4% 的解码 PPL 改善。
