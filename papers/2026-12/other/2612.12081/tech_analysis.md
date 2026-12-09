# Spartan: An IO-Aware Block-Sparse Kernel for Transformer MLP Inference on A100 and H100

- **arXiv ID**: 2612.12081
- **提交日期**: 2026-12-07（v1，abs 页 Submission history）
- **主分类**: cs.DC（块稀疏 MLP kernel / IO 感知）
- **分析日期**: 2026-12-10
- **分析级别**: 基础分析

## 核心速览

- **研究主题**: 稀疏权重矩阵必须配套稀疏 kernel，否则稠密 kernel 照样存读乘每个零——稀疏模型不比稠密快；Spartan 为 SwiGLU MLP 写 Triton IO 感知块稀疏 matmul。
- **一句话总结**: 保留块连续打包（访存随保留权重缩放）+ gate/up/激活融合单 launch；A100/H100 上 Qwen3-8B batch-1 解码吞吐 H100 +21–40%、A100 +33–57%（50–80% MLP 稀疏度）、显存最高减半；decode 超 NVIDIA 2:4 并追平"等宽度稠密 MLP"；compute-bound prefill 自 50% 稀疏度起胜稠密 cuBLAS；50% 预算等精度恢复下 2:4 与整神经元剪枝仍领先。

## 方法要点

1. **IO 感知块打包**：块稀疏格式让内存流量 ∝ 保留权重，这是稀疏真正加速的前提。
2. **SwiGLU 融合**：gate、up、激活三算子融合为单次 launch，减 kernel 开销。
3. **与"减宽稠密"对照**：稀疏 vs 直接变窄的稠密模型是公平对照——decode 追平、prefill 落后，说明稀疏的收益场景主要是访存受限解码。

## 关键结果与一句话评价

- H100 解码 +21–40%、A100 +33–57%、显存最高 −50%；decode 胜 cuSPARSELt 2:4、prefill 自 50% 稀疏度胜稠密。
- **一句话评价**：给 MLP 剪枝研究补上了"kernel 落地"一环；论文自己承认的"等预算下整神经元剪枝仍领先"是诚实的边界声明——稀疏结构的收益依赖访存瓶颈场景。
