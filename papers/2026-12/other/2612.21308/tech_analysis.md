# LatentJoin: Subspace RoPE-Phase Repair and Spectral Anomaly Governance for Fork-Join KV Reuse in Autonomous Network Agent Systems

- **arXiv ID**: 2612.21308
- **提交日期**: 2026-12-14（v1，abs 页 Submission history）
- **主分类**: Artificial Intelligence (cs.AI)
- **分析日期**: 2026-12-16
- **分析级别**: 基础分析（非量化论文，仅三节；基于摘要，全文未逐篇精读，证据边界以摘要为准）

## 核心速览

- **研究主题**: MLA 模型 fork-join KV 复用：512 维压缩潜空间直接修复 RoPE 相位 + 谱潜锥安全守卫。
- **一句话总结**: LatentJoin：潜空间修相位比解包修快 4–10 倍、省 8.89× 内存，还顺手把投毒成功率清零。

## 方法要点

1. 指出 fork-join 多智能体 MLA 工作流复用 KV 的三重挑战：分支 RoPE 相位移位破坏对共享 prompt 与兄弟分支的注意、CacheBlend 类方法需把 512 维潜向量解包成 16 头（内存/流量 ×8.89，128 头模型分析上 ×71.11）、远程 KV 面临 HijackKV 投毒。
2. LatentJoin 直接在 512 维压缩潜空间修复 RoPE 相位，不解包多头。
3. Spectral Latent-Cone Guard 在加载前做谱异常检测，防御隐藏指令投毒。

## 关键结果与一句话评价

50 个多智能体分诊/取证任务（DeepSeek-V2-Lite-Chat）：单节点 join TTFT 4.05×（系统分诊 4.28×），困惑度/KL/事实召回匹敌或优于 CacheBlend 且省 8.89× KV 内存；两节点 TCP 链路上 2K/4K token 分别快 6.38×/10.41×；对标准/隐蔽/标量阻尼自适应攻击的防御成功率从 90–95% 降到 0%。

一句话评价：LatentJoin：潜空间修相位比解包修快 4–10 倍、省 8.89× 内存，还顺手把投毒成功率清零。
