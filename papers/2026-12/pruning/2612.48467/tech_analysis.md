# SphereRoute-Nano: Deploying a 63.5 MiB CPU-Native Hypersphere Router for Edge Routing and Local Wiki Retrieval

- **arXiv ID**: 2612.48467
- **v1 提交日期**: 2026-12-30（cs.CL 主分类，交叉 cs.LG）
- **分析级别**: 基础分析（pruning）
- **证据边界**: 基于 arXiv /abs 页摘要，未读全文。

## 核心速览

- **研究主题**: 边缘 CPU 上的请求路由——从 800M 因果 LM 路由器（568 MiB、2.3 s 延迟）到 63.5 MiB 词表剪枝双语句超球路由器。
- **一句话总结**: SphereRoute-Nano 用词表剪枝的 multilingual-e5-small（保留 100,213 token，tokenizer RSS −73.8%、冷启动 3.47×）+ 五个 Q8_0 ProtoMoE 残差头 + 余弦 MenuFamiliarityGate，在 24,245 条 10 套件评测上达 80.50% micro / 64.43% macro（vs 17 倍大的 BF16 基线 82.38–82.82% micro），全套 Q4 路由器 183.5 MiB RSS、95.3 QPS。

## 方法要点

1. **词表剪枝**：多语言 tokenizer 从 250k 剪到 100,213 token，tokenizer RSS 278.3→65.9 MiB。
2. **超球路由头**：五个核心 Q8_0 ProtoMoE 残差头 + 可选金融头，63.53 MiB 全量 Q8_0 / 54.48 MiB Q4 ONNX。
3. **OOD 门控**：余弦 MenuFamiliarityGate（θ_fam=0.99）+ 可选符号/规则增强；同一骨干复用为 BM25+RRF 稠密检索器。

## 关键结果与一句话评价

24,245 条 10 套件 + 600 OOD：Pure-Neural Q8_0 80.50% micro、70.33% OOD 准确率；Q4 全套 183.5 MiB RSS、K=2..255 延迟近平坦（27.04–27.09 ms P50）、95.3 QPS；BEIR SciFact nDCG@10 0.6644→0.6820。一句话评价：把"tokenizer/词表"纳入剪枝对象并在真实 CPU 内存-延迟预算内验收，是边缘部署论文的扎实范本；精度与 17 倍大模型差距约 2 个点，换取 17× 体积与近常数 K 扩展性，工程权衡清晰。
