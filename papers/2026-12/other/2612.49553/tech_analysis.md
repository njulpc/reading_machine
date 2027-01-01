# When to Resize, When to Prune? Training-Free Visual Token Compression via Rate-Distortion Routing and On-Manifold Selection

- **arXiv ID**: 2612.49553
- **v1 提交日期**: 2026-12-31（cs.CV）
- **分析级别**: 基础分析（other，视觉 token 压缩）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 动态分辨率 VLM 的视觉 token 压缩预算分配——resize 与 prune 各自在何种图像/预算下更优。
- **一句话总结**: 针对"resize 悖论"（同预算下 resize 常胜 pruner，但图表/超高分辨率搜索上失效），ReSnap 用 RD-Router 在跨尺度 resize 失真与空间校准有效秩间权衡、把每张图路由到纯 resize/预缩放/全分辨率剪枝之一，ManifoldSnap 用 Voronoi-medoid 量化把前景权重吸附到完整 token；Qwen3.5-9B 与 Qwen3-VL-4B 全基准每个预算点都胜过 resize 与既有方法，并加速 4K serving、缩短推理轨迹。

## 方法要点

1. **RD-Router**：跨尺度 resize 失真 vs 空间校准有效秩的路由决策。
2. **ManifoldSnap**：轻量 Voronoi-medoid 量化，避免 off-manifold 合并扭曲 token 几何。
3. **免训练**：零阈值、免训练，直接服务现有 VLM。

## 关键结果与一句话评价

全基准每个预算点超 resize 与既有方法，4K serving 加速且推理轨迹更短。一句话评价："先路由后压缩"把 resize vs prune 之争变成 per-image 决策，是审计驱动（发现悖论）方法设计的示范。
