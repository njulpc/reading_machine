# RTAQ（arXiv:2611.37751）复现：终止感知 MoE 混合精度量化

本目录实现论文 **RTAQ: Reasoning Termination Aware Quantization for Mixture of Experts Architectures** 的核心算法，并提供两条可执行路径：

1. **合成 routed-MoE**：运行 Stage I → Stage II → Stage III，验证 closing-position 路由率、终止专家保护、Fisher 敏感性、Lagrangian 位宽分配和 OBS 校正。
2. **Qwen/Qwen3-0.6B 兼容移植**：加载真实模型，捕获 `nn.Linear` 校准输入，构造非均匀码本并执行 GPTQ/OBS，把量化网格权值写回模型后再次完成前向。

> **结构边界**：Qwen3-0.6B 是稠密模型，没有 routed experts。因此 Qwen 路径只能复用通用码本、校准和误差补偿核心，不能也不伪造 RTAQ 的 MoE 终止专家发现。完整 Stage II 与 SwiGLU 双矩阵顺序校正分别在合成 MoE 流程和单元测试中验证。

论文与证据：

- 摘要：https://arxiv.org/abs/2611.37751
- 官方全文：https://arxiv.org/html/2611.37751

## 文件

| 文件 | 内容 |
|---|---|
| `rtaq.py` | NumPy 算法核心、压缩数据结构、混合精度分配与 SwiGLU 校正 |
| `demo.py` | 合成 MoE 全流程和真实 Qwen3-0.6B 线性层量化入口 |
| `test_rtaq.py` | 7 项小张量/单元测试，无需 PyTorch |
| `README.md` | 算法对应、运行方法、验证记录和限制 |

## 算法与论文的对应关系

### Stage I：激活加权非均匀码本库

- 对权值矩阵 `W[n,p]` 按行计算 `mu/std`，归一化为 `Z`。
- 校准输入 `X[t,p]` 构造 `S=X.T@X`，每个归一化权值的质量为 `m[i,j]=std[i]^2*S[j,j]`。
- 按附录 C 在 `[1e-4, 1-1e-4]` 分位范围内构造默认 **B=2048** 的质量加权直方图，界外值 clamp。
- `exact_weighted_kmeans_dp` 用区间 SSE 前缀和与动态规划求直方图上的一维加权 K-means 全局最优解，一次得到所有 K；不是 Lloyd 局部迭代，也不是均匀量化。
- 码本按簇先验做 gauge fixing。**K=3** 使用论文规定的 `[-1,0,+1]`、0.75 均值绝对偏差阈值和 **15 次**三值/仿射交替；**K=4…8** 使用 **5 次**最近码点/行仿射交替。
- 固定 codes 后，以 `S + 1e-4*mean(diag(S))*I` 求解论文 Eq.27 的 2×2 正规方程；退化行保留旧参数，最终行仿射参数模拟 BF16 舍入。

### Stage II：终止感知混合精度分配

- `termination_activation_rates` 只统计包含 `</think>` 的序列：下一 token 为 `</think>` 的位置是 closing position；expert 的激活率是其出现在 closing-position 路由集的比例。
- 默认 `tau=0.8`，保护专家固定 **K=8（3 bit）**。
- 非保护专家候选为 **K=3…6**。成本可由 `fisher_sensitivity` 计算：`T/2 * sum((g*delta)^2)`；`output_reconstruction_cost` 也提供论文的 Fisher-free 输出误差备选。
- 多选背包用 `Delta(e,K)+lambda*log2(K)` 解耦所有候选，并对 lambda 二分；随后按“敏感性下降/新增 bit”填充离散余量。可选 `allowed_levels` 实现论文 trust region。
- 默认使用附录的 **outside-budget pinning**，即保护专家 3 bit 另计；`pin_inside_budget=True` 可切换为全局预算内保护。
- **原文记号差异**：主文 Eq.11 的预算为 `log2(K)`，附录 D.2 的 Lagrangian 简写为 `lambda*K`。本实现采用前者，以保持与论文报告的 logical bits/weight 口径一致。

### Stage III：固定码本 GPTQ/OBS 与输出增益

- Hessian 使用路由权重平方加权的输入二阶矩，阻尼为 `eta*mean(diag(H))*I`，`eta` 可从论文网格 `{0.01,0.03,0.1,0.3,1}` 选择。
- 逐列量化**当前补偿后**的权值到最近非均匀码点，再通过逆 Hessian 的 upper Cholesky 因子把误差传播给未处理列。codes 可以改变，但 codebook、K 和存储逻辑不变。
- OBS 后按 Eq.39 重拟合行仿射并模拟 BF16 存储；`verify_grid` 数值检查每个权值都位于原码本网格。
- `recalibrate_swiglu_expert` 实现完整顺序：先校正 fused gate/up，用**校正后的中间激活**构造 down Hessian，再校正 down；最后以 `gamma=<q,r>/<q,q>` 求标量输出增益，并只折叠到 down projection 的 `mu/alpha`。
- routed tokens 少于 **64** 时保持 `gamma=1`；Qwen 普通线性层演示复用同一最小二乘增益，但不能据此宣称复现 MoE 非线性误差的全部来源。

## 环境与命令

核心验证只需要 NumPy：

```bash
cd scripts/quantization/2611.37751
python -m py_compile rtaq.py demo.py test_rtaq.py
python -m unittest -v test_rtaq.py
python demo.py --mode synthetic --histogram-bins 256
```

`--histogram-bins 256` 仅用于快速演示；默认及论文设置为 2048。对该小张量示例，有效 bin 数不超过矩阵权值数，因此两种设置得到相同离散规模上限。

真实 Qwen 路径需要额外安装 PyTorch、Transformers、safetensors 和 huggingface_hub，并需能够访问 Hugging Face 权重：

```bash
# 建议在自己的虚拟环境中安装依赖
python -m pip install numpy torch transformers safetensors huggingface_hub

# 默认量化 model.model.layers.0.self_attn.q_proj 到 K=4（2 logical bit）
python demo.py --mode qwen --qwen-k 4 --calibration-tokens 128

# 同时保存 codes、codebook 和行仿射参数
python demo.py --mode qwen --qwen-k 4 \
  --save-artifact ./qwen3_0_6b_q_proj_rtaq_k4.npz
```

Qwen 演示执行以下真实步骤：加载模型和 tokenizer → 在两条校准文本上执行前向并 hook 目标层输入 → 构造 K=3…8 码本库 → 对选定 K 做 OBS/仿射/增益校正 → 把重建后的码本网格权值写回 `nn.Linear` → 再次执行完整模型前向并比较 logits。可选 `.npz` 保存压缩表示。

## 本机实际验证记录

运行环境：任务托管 Python 3.12，NumPy 可用，CPU；初始环境没有 `torch`、`transformers`、`safetensors`、`huggingface_hub`。

### 已通过

```text
python -m py_compile rtaq.py demo.py test_rtaq.py
python -m unittest -v test_rtaq.py
Ran 7 tests — OK
```

覆盖：精确 DP 解、K=3…8 码点范围与网格成员、K=3 固定三值码本、终止路由率、保护集合与位宽预算、Fisher 数值公式、固定码本 OBS、输出增益阈值，以及 SwiGLU 双矩阵顺序校正。

合成 routed-MoE 实际命令：

```text
python demo.py --mode synthetic --histogram-bins 256
```

固定随机种子 7 的结果：

- 6 个专家，expert 0 的 closing-position 路由率为 **0.9**，被保护为 **K=8**；其余专家分配为 `K={3,5,4,4,4}`。
- 非保护专家平均 **1.981378 bit**，含预算外保护后的总平均 **2.151148 bit**，满足设定约束。
- 聚合计路由输出相对误差：选定 bank 为 **0.164545**，OBS/仿射/增益后为 **0.146963**。
- 所有最终矩阵均通过固定码本网格检查。

这些数字只是本实现的小张量正确性证据，**不是论文 30B–80B MoE 模型的精度复现**。

### 真实 Qwen 运行的阻塞

实际尝试：

```text
python demo.py --mode qwen --qwen-k 4 --calibration-tokens 32
```

真实返回：

```text
status = blocked_missing_dependency
ModuleNotFoundError: No module named 'torch'
```

因此本次没有完成 Qwen3-0.6B 权重下载、真实模型前向或精度测量；这不是“权重下载失败”，而是在下载之前即被缺少 PyTorch 阻塞。代码已实现真实加载与量化路径，但其在当前机器上的端到端结果不得视为已验证。

## 复现限制

- 当前保存格式是 `codes + codebook + mu + alpha` 的 `.npz`，Qwen 演示将网格权值写回普通 `nn.Linear`；没有实现论文专用 packed MoE CUDA kernel，不声称显存或吞吐加速。
- 逻辑位宽为 `log2(K)`，不含索引物理对齐、码本和行仿射参数开销。
- 未在真实长链推理 MoE 上复测终止率、AIME 或 LiveCodeBench，也未复现论文 6.3× 显存和约 2× 吞吐结果。
- NumPy 版本优先保证算法透明和可测试性；完整 30B–80B 模型需要批量 CPU/GPU 优化、真实路由日志和 held-out damping/trust-region 选择。
