# ClipForest: Exploiting Anatomical Continuity for Visual Token Compression in 3D Medical Images

- **arXiv ID**: 2612.47583
- **v1 提交日期**: 2026-12-30（cs.CV）
- **分析级别**: 基础分析（other，视觉 token 压缩）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 3D 医学图像（高分辨率 CT）的视觉 token 压缩——既有方法选代表切片或显著 token，忽视相邻切片的解剖连续性，重复结构浪费 token 预算。
- **一句话总结**: ClipForest 免训练、模型无关：编码前把体积分成 clip 并合并高相似切片（无学习参数），编码后每 clip 建森林——解剖连续性树抓跨切片重复结构、局部体积树抓 clip 内后期出现的显著区；Lingshu-7B + DeepTumorVQA 上 5% token 保持 103.5% 原始精度、TTFT −48.0%，三个医学 VLM × 三个 3D CT 基准在 5%/10%/20% 保持率下 SOTA 精度-延迟权衡。

## 方法要点

1. **编码前 clip 内切片合并**：相似切片合并减 encoder 计算，零可学习参数。
2. **双树结构**：解剖连续性树（跨切片对应）+ 局部体积树（后期显著区）。
3. **免训练模型无关**：适配任意医学 VLM。

## 关键结果与一句话评价

5% token、103.5% 精度、TTFT −48.0%；三模型三基准 5/10/20% 保持率 SOTA 权衡。一句话评价：把医学先验（解剖连续性）编码为树结构是领域感知的压缩设计范本；"精度超 100%"提示其合并还起到去噪作用。
