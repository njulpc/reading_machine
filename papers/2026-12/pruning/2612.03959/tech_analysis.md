# VP-OBS: Visual Token Pruning with Multi-Objective Optimal Brain Surgeon

## 核心速览

- **研究主题**：多模态大模型（MLLM）视觉 token 剪枝的"选择-补偿"耦合优化——把 OBS（最优脑外科）的删除-补偿原则迁移到 token 剪枝。
- **一句话总结**：VP-OBS 在解码器 Layer 0（无需前置稠密层累积统计）直接执行两阶段剪枝：CKC（条件核覆盖）贪心选出信息性 token 子集，再有界 QP 求解严格正的注意力质量 m*≥ℓ·1 并以 log m* 加性 logit-bias 注入（不改保留 token 的 embedding、零特征失真），在 Qwen3-VL-30B-A3B 上 50% 保留率 TextVQA 84.36%（稠密 84.72%）、25% 保留率 POPE F1 88.01%（稠密 88.60%），10% 极端保留率下 LLaVA-1.5-7B 保留 94.12% 稠密精度；编译为 CUDA Graph 后选择器时延 4.51 ms（3.26×），KV cache 压缩 3.8×。

## 研究背景与动机 (Background & Motivation)

高分辨率图像产生数百到数千视觉 token，自注意二次方增长、视觉 KV 序列膨胀。免训练视觉剪枝沿两个相互依赖的轴进行：选择（FastV 按解码器注意力打分、PyramidDrop 深度渐进丢弃、CDPruner 用 instruction 条件 DPP）与补偿（删 token 扭曲注意力归一化分母导致 logit collapse；ToMe 加簇大小、ERA 回收成 anchor 质心注入启发式 bias）。现有方法两轴割裂且都是启发式：孤立打分忽略幸存 token 集体重建特征空间的能力，补偿缺乏从重建目标出发的形式推导。OBS 的启示：剪枝一个权重必须伴随剩余参数的解析重拟合以最小化输出扰动——迁移到 token 剪枝，删除一组 token 应耦合幸存 token 注意力贡献的最优重加权。

## 核心方法与创新点 (Methodology & Innovations)

1. **多目标二次重建几何**：统一三个被剪枝扰动的物理量——视觉覆盖 C（归一化特征+注意力 profile 拼接 f=[norm(x); √β norm(y)]，β=0.25，带宽 τ² 取视觉 token 间中位距离的高斯核，C=εᵀKε）、注意力分区 P（相对漂移 c_hq=Σ ε_i a_hqi 按头尺度归一）、局部输出响应 O（质量重加权下精确输出扰动 ô−o=u/(1+c) 的一阶线性化）。合并得正则 Gram 矩阵 H=G+λI 的严格凸二次几何。
2. **CKC 选择**：贪心迭代偏向"尚未被保留 token 表示"的信息、对稠密冗余视觉方向降权（残差核消减）。
3. **正质量 QP 补偿**：固定支撑解有界约束 QP 得 m*，log m* 注入注意力 logits（z'=z+log m*），log-mass bias 跨解码层与 KV cache 持久存在，零特征失真。
4. **Layer-0 直接剪枝**：不需要多个前置稠密层累积统计（ℓ_dense=0）。
5. **GPU 编译**：Schur 更新迭代、残差核消减、active-set QP 封装进单次 CUDA Graph 捕获，后续剪枝调用全 GPU 执行无 CPU 干预。

## 实验设计与结果 (Experiments & Results)

- **设置**：Qwen3-VL-4B/8B/30B-A3B 与 LLaVA-1.5-7B/13B；六个多模态基准；保留率 b∈{0.50,0.25,0.10}；FastV/CDPruner/ERA-PD-NR/PyramidDrop 基线；21,579 实例机制消融。
- **关键数字**：
  - Qwen3-VL-30B-A3B 50% 保留：TextVQA 84.36 vs 稠密 84.72；25% 保留：POPE F1 88.01 vs 88.60；25% 预算下综合 98.89% 相对稠密（FastV 81.90、ERA-PD-NR 98.15）。
  - 极端 10% 保留：LLaVA-1.5-7B 94.12% 稠密精度（FastV 65.04、CDPruner 83.37、ERA-PD-NR 91.42）、LLaVA-13B 96.47%、Qwen3-VL-8B 85.08%、Qwen3-VL-30B 89.39%。
  - 硬件（Qwen3-VL-8B、MMStar、r=0.25）：未编译选择器 14.71 ms，编译后中位 4.51 ms（P90 9.66 ms，3.26×）；剪 75% 视觉 token 后每 token 解码 42.07→38.13 ms（1.10×），prefill KV cache 峰值 0.993→0.259 GB（3.8×），且生成 bit-exact。
- **机制发现**：覆盖驱动选择主导一阶保留；有界 QP 注意力重拟合拯救归一化崩溃；零失真干净剪枝 vs 特征回收存在权衡；log-mass bias 在解码层间持续存在；首 token KL 对齐揭示任务脆弱性谱系。

## 局限性与未来展望 (Limitations & Future Work)

- 解码加速仅 1.10×（视觉 token 剪枝主要省 prefill 与显存，对自回归解码的算力节省有限）；选择器仍需每请求一次 QP。
- 补偿以 logit bias 形式不改变 embedding，对需要精细空间重排的任务（如密集 OCR 小字）可能不如特征回收类方法；零失真与回收的权衡在极端稀疏下才显现。
- 评测限于 VLM 静态图像理解基准，未测视频/长文档场景；Layer-0 剪枝对视觉编码器在 earlier stage 的影响未讨论。
- QP 与核矩阵构建的成本随视觉 token 数增长（N² 核），超高分图像的可扩展性依赖编译与近似。

## 学术启发 (Takeaways for My Research)

1. **OBS 思想可泛化到非权重压缩对象**：删除-补偿 + 共享二次几何是通用框架，可迁移到 KV cache 条目删除、专家混合（MoE）专家剪枝、视觉 token 合并——凡"删元素+剩余元素可调权重"的场景都适用。
2. **"补偿用 logit bias 而非改特征"的零失真路线**：与量化中的"scale/zero-point 外置"异曲同工，提示剪枝补偿可以不改表示、只改读出，利于 kernel 化与 bit-exact 部署。
3. **选择器时延是落地瓶颈**：4.51 ms 的选择器时延 vs 1.10× 解码加速表明预填充型剪枝的价值在 KV 显存与首 token 时延，做剪枝论文应同时报告选择器成本。
4. 复现门槛低：CKC+QP 全可用 numpy/torch 实现（高斯核+贪心+active-set QP），小 VLM 上即可验证 10% 保留率的相对精度保持。
